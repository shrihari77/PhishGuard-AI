import socket
import ipaddress
import ssl
import re
import httpx
from datetime import datetime, timezone
from urllib.parse import urlparse
import dns.resolver

def is_ip_address(hostname: str) -> bool:
    """
    Checks if a hostname is a direct IPv4 or IPv6 address.
    """
    if not hostname:
        return False
    clean_host = hostname.strip("[]")
    try:
        ipaddress.ip_address(clean_host)
        return True
    except ValueError:
        return False

def is_safe_ip(ip_str: str) -> bool:
    """
    Validates if an IP address is publicly routable and safe.
    Rejects loopback, private, link-local, multicast, and cloud metadata.
    """
    try:
        ip = ipaddress.ip_address(ip_str)
        # Check standard unsafe characteristics
        if (ip.is_loopback or 
            ip.is_private or 
            ip.is_link_local or 
            ip.is_multicast or 
            ip.is_unspecified or 
            ip.is_reserved):
            return False
        
        # Explicit check for AWS/OpenStack/Azure metadata endpoint
        if str(ip) == "169.254.169.254":
            return False
            
        return True
    except ValueError:
        return False

def resolve_hostname_ips(hostname: str) -> list[str]:
    """
    Resolves hostname to both IPv4 and IPv6 addresses using system DNS.
    """
    ips = []
    try:
        addr_info = socket.getaddrinfo(hostname, None)
        for item in addr_info:
            ip = item[4][0]
            if ip not in ips:
                ips.append(ip)
    except socket.gaierror:
        # DNS resolution failure
        pass
    return ips

def validate_url_safety(url: str) -> tuple[bool, str]:
    """
    Verifies that a URL is safe to request. Protects against SSRF.
    Only allows http/https schemes.
    Checks resolved IPs for local, private, or loopback networks.
    """
    try:
        parsed = urlparse(url)
        scheme = parsed.scheme.lower()
        if scheme not in ("http", "https"):
            return False, f"Unsupported scheme: '{scheme}'. Only HTTP and HTTPS are permitted."
        
        hostname = parsed.hostname
        if not hostname:
            return False, "Malformed URL: missing hostname."
        
        # Validate hostname direct IP
        if is_ip_address(hostname):
            clean_host = hostname.strip("[]")
            if not is_safe_ip(clean_host):
                return False, f"Unsafe target IP: {hostname}."
            return True, ""
        
        # Resolve domain hostname
        ips = resolve_hostname_ips(hostname)
        if not ips:
            return False, f"DNS resolution failed: unable to resolve host '{hostname}'."
        
        # Check resolved IPs
        for ip in ips:
            if not is_safe_ip(ip):
                return False, f"Hostname '{hostname}' resolves to unsafe IP address: {ip}."
                
        return True, ""
    except Exception as e:
        return False, f"URL validation failed: {str(e)}"

def query_dns_records(domain: str) -> dict:
    """
    Queries standard DNS records (A, AAAA, NS, MX, TXT) using dnspython.
    """
    dns_info = {
        "A": [],
        "AAAA": [],
        "NS": [],
        "MX": [],
        "TXT_present": False
    }
    
    # Resolve A records
    try:
        answers = dns.resolver.resolve(domain, 'A')
        dns_info["A"] = [str(rdata) for rdata in answers]
    except Exception:
        pass
        
    # Resolve AAAA records
    try:
        answers = dns.resolver.resolve(domain, 'AAAA')
        dns_info["AAAA"] = [str(rdata) for rdata in answers]
    except Exception:
        pass
        
    # Resolve NS records
    try:
        answers = dns.resolver.resolve(domain, 'NS')
        dns_info["NS"] = [str(rdata) for rdata in answers]
    except Exception:
        pass
        
    # Resolve MX records
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        dns_info["MX"] = [f"{rdata.preference} {rdata.exchange}" for rdata in answers]
    except Exception:
        pass
        
    # Check TXT presence
    try:
        answers = dns.resolver.resolve(domain, 'TXT')
        dns_info["TXT_present"] = len(answers) > 0
    except Exception:
        pass
        
    return dns_info

def check_hostname_match(hostname: str, cert: dict) -> bool:
    """
    Helper to verify if a hostname matches the CN or SANs in an SSL certificate.
    """
    def match_pattern(host: str, pattern: str) -> bool:
        if pattern.startswith("*."):
            suffix = pattern[2:]
            return host.endswith(suffix) and host.count(".") == suffix.count(".") + 1
        return host.lower() == pattern.lower()

    # Check Common Name (CN)
    cn = None
    for sub in cert.get("subject", []):
        for item in sub:
            if item[0] == "commonName":
                cn = item[1]
                break
    
    if cn and match_pattern(hostname, cn):
        return True
        
    # Check Subject Alternative Names (SANs)
    for san in cert.get("subjectAltName", []):
        if san[0] == "DNS" and match_pattern(hostname, san[1]):
            return True
            
    return False

def check_ssl_certificate(hostname: str) -> dict:
    """
    Validates HTTPS state and retrieves SSL certificate metadata.
    Does not crash on invalid certificates; instead reports the validity status.
    """
    cert_info = {
        "https_enabled": False,
        "certificate_available": False,
        "certificate_valid": False,
        "hostname_match": False,
        "issuer": None,
        "expiry_date": None,
        "subject_cn": None,
        "error": None
    }
    
    # Try connecting with standard context validation
    try:
        context = ssl.create_default_context()
        # Set a low timeout to prevent hanging the scan
        with socket.create_connection((hostname, 443), timeout=3.0) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                cert_info["https_enabled"] = True
                cert_info["certificate_available"] = True
                cert_info["certificate_valid"] = True
                cert_info["hostname_match"] = True
                
                if cert:
                    # Extract CN
                    for sub in cert.get("subject", []):
                        for item in sub:
                            if item[0] == "commonName":
                                cert_info["subject_cn"] = item[1]
                    # Extract Issuer
                    for issuer_sub in cert.get("issuer", []):
                        for item in issuer_sub:
                            if item[0] == "commonName":
                                cert_info["issuer"] = item[1]
                    # Extract Expiry
                    cert_info["expiry_date"] = cert.get("notAfter")
                    
        return cert_info
    except ssl.SSLCertVerificationError as e:
        # SSL Handshake succeeded but validation failed
        cert_info["https_enabled"] = True
        cert_info["certificate_available"] = True
        cert_info["certificate_valid"] = False
        cert_info["error"] = f"SSL Verification Failed: {str(e.reason)}"
        
        # Fallback: Connect ignoring validation to gather metadata for explanation
        try:
            unverified_context = ssl.create_default_context()
            unverified_context.check_hostname = False
            unverified_context.verify_mode = ssl.CERT_NONE
            with socket.create_connection((hostname, 443), timeout=3.0) as sock:
                with unverified_context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    if cert:
                        for sub in cert.get("subject", []):
                            for item in sub:
                                if item[0] == "commonName":
                                    cert_info["subject_cn"] = item[1]
                        for issuer_sub in cert.get("issuer", []):
                            for item in issuer_sub:
                                if item[0] == "commonName":
                                    cert_info["issuer"] = item[1]
                        cert_info["expiry_date"] = cert.get("notAfter")
                        cert_info["hostname_match"] = check_hostname_match(hostname, cert)
        except Exception:
            pass
        return cert_info
    except Exception as e:
        # Host doesn't support HTTPS or connection failed
        cert_info["https_enabled"] = False
        cert_info["error"] = str(e)
        return cert_info

def parse_rdap_data(rdap_json: dict) -> dict:
    """
    Parses structural events and entity roles from RDAP JSON payloads.
    """
    creation_date = None
    expiration_date = None
    registrar = None
    
    # Process events for dates
    events = rdap_json.get("events", [])
    for event in events:
        action = event.get("eventAction", "").lower()
        date_str = event.get("eventDate")
        if not date_str:
            continue
        if action in ("registration", "created"):
            creation_date = date_str
        elif action in ("expiration", "expiry"):
            expiration_date = date_str
            
    # Process entities for registrar
    entities = rdap_json.get("entities", [])
    for entity in entities:
        roles = entity.get("roles", [])
        if "registrar" in roles:
            vcard = entity.get("vcardArray", [])
            if len(vcard) > 1:
                for prop in vcard[1]:
                    if prop[0] == "fn":
                        registrar = prop[3]
                        break
            if registrar:
                break
            
            # Recursive check for sub-entities
            sub_entities = entity.get("entities", [])
            for sub_ent in sub_entities:
                sub_roles = sub_ent.get("roles", [])
                if "registrar" in sub_roles:
                    sub_vcard = sub_ent.get("vcardArray", [])
                    if len(sub_vcard) > 1:
                        for prop in sub_vcard[1]:
                            if prop[0] == "fn":
                                registrar = prop[3]
                                break
                if registrar:
                    break
        if registrar:
            break
            
    # Calculate age in days
    age_days = None
    if creation_date:
        try:
            # Creation string can look like: "1995-09-04T04:00:00Z"
            clean_date = creation_date.rstrip("Z")
            if "T" in clean_date:
                clean_date = clean_date.split("T")[0]
            dt = datetime.strptime(clean_date, "%Y-%m-%d")
            # Force UTC timezone-aware comparison
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            age_days = (now - dt).days
        except Exception:
            pass

    return {
        "creation_date": creation_date,
        "expiration_date": expiration_date,
        "registrar": registrar,
        "age_days": age_days
    }

async def query_rdap_info(domain: str) -> dict:
    """
    Asynchronously queries public RDAP bootstrap to get registration details.
    """
    url = f"https://rdap.org/domain/{domain}"
    async with httpx.AsyncClient(timeout=4.0, follow_redirects=True) as client:
        try:
            response = await client.get(url)
            if response.status_code == 200:
                data = response.json()
                parsed = parse_rdap_data(data)
                return {
                    "available": True,
                    **parsed
                }
            elif response.status_code == 404:
                return {
                    "available": False,
                    "reason": f"RDAP registry returned 404 (not registered) for domain: {domain}"
                }
            else:
                return {
                    "available": False,
                    "reason": f"RDAP registry returned HTTP status code: {response.status_code}"
                }
        except Exception as e:
            return {
                "available": False,
                "reason": f"RDAP lookup failed: {str(e)}"
            }
