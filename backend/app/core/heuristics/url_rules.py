import math
import re
import ipaddress
from urllib.parse import urlparse
from collections import Counter
import tldextract

# Standard list of keywords common in phishing campaigns (sensitive logins, fake security alerts, brand typosquatting context)
SUSPICIOUS_KEYWORDS = {
    "login", "signin", "verify", "verification", "secure", "account",
    "banking", "update", "support", "webscr", "ebayisapi", "paypal",
    "wallet", "claim", "bonus", "gift", "free", "alert", "admin"
}

def calculate_entropy(text: str) -> float:
    """
    Calculates Shannon Entropy of a string to measure its randomness.
    Phishing sites often use high-entropy random domains.
    """
    if not text:
        return 0.0
    entropy = 0.0
    length = len(text)
    counts = Counter(text)
    for count in counts.values():
        prob = count / length
        entropy -= prob * math.log2(prob)
    return round(entropy, 4)

def is_ip_address(hostname: str) -> bool:
    """
    Checks if a hostname is a direct IPv4 or IPv6 address.
    """
    if not hostname:
        return False
    # Strip brackets for IPv6 if present
    clean_host = hostname.strip("[]")
    try:
        ipaddress.ip_address(clean_host)
        return True
    except ValueError:
        return False

def analyze_url_features(url: str) -> dict:
    """
    Parses a URL, extracts structural features, and returns structured evidence format.
    """
    # Parse URL
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    hostname = parsed.hostname or ""
    path = parsed.path
    query = parsed.query

    # Extract domain parts using tldextract (handles compound TLDs like .co.uk correctly)
    extracted = tldextract.extract(url)
    subdomain = extracted.subdomain
    registered_domain = extracted.registered_domain

    # Feature calculations
    url_len = len(url)
    host_len = len(hostname)
    dot_count = url.count(".")
    hyphen_count = url.count("-")
    digit_count = sum(c.isdigit() for c in url)
    
    # Count special characters (excluding letters, numbers, and standard delimiters like : / .)
    special_char_pattern = re.compile(r"[^a-zA-Z0-9\:\/\.\-]")
    special_char_count = len(special_char_pattern.findall(url))

    # Subdomain processing
    subdomains_list = [s for s in subdomain.split(".") if s] if subdomain else []
    subdomain_count = len(subdomains_list)

    # Check for IP address instead of domain name
    has_ip = is_ip_address(hostname)

    # Check HTTPS usage
    is_https = (scheme == "https")

    # Check for suspicious keywords in the hostname, subdomains or path
    found_keywords = []
    lower_url = url.lower()
    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in lower_url:
            found_keywords.append(keyword)
    has_suspicious_keywords = len(found_keywords) > 0

    # Calculate entropy of the URL and the domain
    url_entropy = calculate_entropy(url)
    domain_entropy = calculate_entropy(registered_domain or hostname)

    # Construct the structured feature output
    features = {
        "scheme": {
            "feature": "scheme",
            "value": scheme,
            "explanation": "The URL communication protocol scheme."
        },
        "hostname": {
            "feature": "hostname",
            "value": hostname,
            "explanation": "The target website hostname."
        },
        "registered_domain": {
            "feature": "registered_domain",
            "value": registered_domain,
            "explanation": "The registered domain name."
        },
        "subdomain": {
            "feature": "subdomain",
            "value": subdomain,
            "explanation": "The subdomains prefixed to the domain."
        },
        "path": {
            "feature": "path",
            "value": path,
            "explanation": "The server path to the resource."
        },
        "query_presence": {
            "feature": "query_presence",
            "value": bool(query),
            "explanation": "Indicates if query parameters are present in the URL."
        },
        "url_length": {
            "feature": "url_length",
            "value": url_len,
            "explanation": "Length of the complete URL string."
        },
        "hostname_length": {
            "feature": "hostname_length",
            "value": host_len,
            "explanation": "Length of the website hostname."
        },
        "dot_count": {
            "feature": "dot_count",
            "value": dot_count,
            "explanation": "Number of dot (.) characters in the URL."
        },
        "hyphen_count": {
            "feature": "hyphen_count",
            "value": hyphen_count,
            "explanation": "Number of hyphen (-) characters in the URL."
        },
        "digit_count": {
            "feature": "digit_count",
            "value": digit_count,
            "explanation": "Total number of numeric digits in the URL."
        },
        "special_character_count": {
            "feature": "special_character_count",
            "value": special_char_count,
            "explanation": "Count of non-alphanumeric special characters in the URL."
        },
        "is_ip_address": {
            "feature": "is_ip_address",
            "value": has_ip,
            "explanation": "True if the URL directly references an IP address instead of a domain name."
        },
        "is_https": {
            "feature": "is_https",
            "value": is_https,
            "explanation": "True if the site uses the secure HTTPS protocol."
        },
        "suspicious_keywords": {
            "feature": "suspicious_keywords",
            "value": has_suspicious_keywords,
            "explanation": f"True if suspicious keywords were found. Detected: {found_keywords}" if has_suspicious_keywords else "No suspicious keywords detected in the URL."
        },
        "subdomain_count": {
            "feature": "subdomain_count",
            "value": subdomain_count,
            "explanation": "Number of individual subdomains detected."
        },
        "url_entropy": {
            "feature": "url_entropy",
            "value": url_entropy,
            "explanation": "Shannon entropy score of the URL string."
        },
        "domain_entropy": {
            "feature": "domain_entropy",
            "value": domain_entropy,
            "explanation": "Shannon entropy score of the domain part."
        }
    }

    return features
