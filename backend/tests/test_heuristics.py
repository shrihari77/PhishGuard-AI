from app.core.heuristics.url_rules import (
    calculate_entropy,
    is_ip_address,
    analyze_url_features
)

def test_calculate_entropy():
    # Constant string should have 0 entropy
    assert calculate_entropy("aaaaa") == 0.0
    
    # Higher diversity string should have higher entropy
    ent1 = calculate_entropy("abcde")
    ent2 = calculate_entropy("abcdefgh")
    assert ent2 > ent1
    assert ent1 > 0

def test_is_ip_address():
    assert is_ip_address("192.168.1.1") is True
    assert is_ip_address("[::1]") is True
    assert is_ip_address("example.com") is False
    assert is_ip_address("127.0.0.999") is False  # Invalid IP format

def test_analyze_url_features_standard():
    url = "https://sub.my-test-domain.com:8000/path/to/resource?param=123"
    features = analyze_url_features(url)
    
    assert features["scheme"]["value"] == "https"
    assert features["hostname"]["value"] == "sub.my-test-domain.com"
    assert features["registered_domain"]["value"] == "my-test-domain.com"
    assert features["subdomain"]["value"] == "sub"
    assert features["subdomain_count"]["value"] == 1
    assert features["query_presence"]["value"] is True
    assert features["is_https"]["value"] is True
    assert features["is_ip_address"]["value"] is False
    assert features["url_length"]["value"] == len(url)
    assert features["dot_count"]["value"] == 2
    assert features["hyphen_count"]["value"] == 2

    assert features["digit_count"]["value"] == 7
    # Let's count digits in: 'https://sub.my-test-domain.com:8000/path/to/resource?param=123'
    # digits: 8, 0, 0, 0, 1, 2, 3 -> yes, 7 digits.
    assert features["digit_count"]["value"] == 7


def test_analyze_url_features_suspicious():
    url = "http://paypal-login-verify.com/secure"
    features = analyze_url_features(url)
    
    assert features["is_https"]["value"] is False
    assert features["suspicious_keywords"]["value"] is True
    # Verify PayPal and login are noted as detected
    explanation = features["suspicious_keywords"]["explanation"]
    assert "paypal" in explanation.lower()
    assert "login" in explanation.lower()
