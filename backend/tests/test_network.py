import socket
import pytest
from unittest.mock import patch, MagicMock
from app.core.network.dns_whois import (
    is_safe_ip,
    validate_url_safety,
    query_dns_records,
    check_ssl_certificate,
    query_rdap_info
)

def test_is_safe_ip():
    # Public IPs
    assert is_safe_ip("8.8.8.8") is True
    assert is_safe_ip("2606:4700:4700::1111") is True
    
    # Private / Local / Unsafe IPs
    assert is_safe_ip("127.0.0.1") is False
    assert is_safe_ip("10.0.0.15") is False
    assert is_safe_ip("192.168.1.1") is False
    assert is_safe_ip("172.16.31.254") is False
    assert is_safe_ip("169.254.169.254") is False  # cloud metadata
    assert is_safe_ip("::1") is False  # IPv6 loopback
    assert is_safe_ip("fe80::1") is False  # IPv6 link-local
    assert is_safe_ip("224.0.0.1") is False  # Multicast
    
    # Invalid IP
    assert is_safe_ip("abc.def.ghi.jkl") is False

@patch("app.core.network.dns_whois.resolve_hostname_ips")
def test_validate_url_safety(mock_resolve):
    # Public Safe Domain
    mock_resolve.return_value = ["8.8.8.8"]
    is_safe, reason = validate_url_safety("https://google.com")
    assert is_safe is True
    assert reason == ""
    
    # Localhost string directly
    mock_resolve.return_value = ["127.0.0.1"]
    is_safe, reason = validate_url_safety("http://localhost")
    assert is_safe is False
    assert "resolves to unsafe IP address" in reason
    
    # Private IP direct URL
    is_safe, reason = validate_url_safety("http://192.168.1.1")
    assert is_safe is False
    assert "Unsafe target IP" in reason

    # Unsupported Scheme
    is_safe, reason = validate_url_safety("ftp://example.com")
    assert is_safe is False
    assert "Unsupported scheme" in reason
    
    # DNS failure
    mock_resolve.return_value = []
    is_safe, reason = validate_url_safety("https://failsdns12345.com")
    assert is_safe is False
    assert "DNS resolution failed" in reason

@patch("dns.resolver.resolve")
def test_query_dns_records(mock_resolve):
    # Mock A record resolution
    mock_a = MagicMock()
    mock_a.__str__.return_value = "93.184.216.34"
    
    # Mock resolve to return our mock A records for type 'A'
    def side_effect(domain, rdtype):
        if rdtype == 'A':
            return [mock_a]
        raise Exception("Record not found")
        
    mock_resolve.side_effect = side_effect
    
    dns_info = query_dns_records("example.com")
    assert "93.184.216.34" in dns_info["A"]
    assert len(dns_info["AAAA"]) == 0
    assert dns_info["TXT_present"] is False

@patch("socket.create_connection")
@patch("ssl.create_default_context")
def test_check_ssl_certificate_valid(mock_ssl_context, mock_socket_conn):
    # Set up mock certificate output
    mock_cert = {
        "subject": ((("commonName", "example.com"),),),
        "issuer": ((("commonName", "Let's Encrypt"),),),
        "notAfter": "Oct 15 00:00:00 2026 GMT"
    }
    
    # Mock wrap_socket to return a mock socket with getpeercert returning mock_cert
    mock_ssock = MagicMock()
    mock_ssock.getpeercert.return_value = mock_cert
    
    mock_context_instance = MagicMock()
    mock_context_instance.wrap_socket.return_value.__enter__.return_value = mock_ssock
    mock_ssl_context.return_value = mock_context_instance
    
    cert_info = check_ssl_certificate("example.com")
    assert cert_info["https_enabled"] is True
    assert cert_info["certificate_available"] is True
    assert cert_info["certificate_valid"] is True
    assert cert_info["subject_cn"] == "example.com"
    assert cert_info["issuer"] == "Let's Encrypt"
    assert cert_info["expiry_date"] == "Oct 15 00:00:00 2026 GMT"

@pytest.mark.asyncio
@patch("httpx.AsyncClient.get")
async def test_query_rdap_info_success(mock_get):
    # Mock successful RDAP response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "events": [
            {"eventAction": "registration", "eventDate": "2020-01-01T00:00:00Z"},
            {"eventAction": "expiration", "eventDate": "2028-01-01T00:00:00Z"}
        ],
        "entities": [
            {
                "roles": ["registrar"],
                "vcardArray": [
                    "vcard",
                    [
                        ["version", {}, "text", "4.0"],
                        ["fn", {}, "text", "Mock Registrar LLC"]
                    ]
                ]
            }
        ]
    }
    mock_get.return_value = mock_response
    
    rdap_info = await query_rdap_info("example.com")
    assert rdap_info["available"] is True
    assert rdap_info["registrar"] == "Mock Registrar LLC"
    assert rdap_info["creation_date"] == "2020-01-01T00:00:00Z"
    assert rdap_info["age_days"] is not None
    assert rdap_info["age_days"] > 0

@pytest.mark.asyncio
@patch("httpx.AsyncClient.get")
async def test_query_rdap_info_missing(mock_get):
    # Mock RDAP 404 response
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response
    
    rdap_info = await query_rdap_info("non-existent-domain.xyz")
    assert rdap_info["available"] is False
    assert "404" in rdap_info["reason"]
