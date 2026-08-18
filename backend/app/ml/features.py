import sys
import os
from urllib.parse import urlparse

# Ensure backend path is configured for module loading
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from app.core.heuristics.url_rules import analyze_url_features

# Stable ordering of feature names for training and inference
FEATURE_NAMES = [
    "url_length",
    "hostname_length",
    "path_length",
    "query_length",
    "dot_count",
    "hyphen_count",
    "digit_count",
    "special_character_count",
    "subdomain_count",
    "is_ip_address",
    "is_https",
    "suspicious_keywords",
    "url_entropy",
    "domain_entropy",
    "presence_of_at",
    "presence_of_double_slash"
]

def extract_features_for_model(url: str) -> list:
    """
    Extracts URL features in the exact order specified by FEATURE_NAMES.
    Returns a list of float/integer values.
    """
    # Reuse existing URL rules engine
    raw_features = analyze_url_features(url)
    
    # Parse URL additional details
    parsed = urlparse(url)
    path_len = len(parsed.path)
    query_len = len(parsed.query)
    has_at = 1 if "@" in url else 0
    # Double slash check inside path (redirect attempts)
    has_double_slash = 1 if "//" in parsed.path else 0

    # Build features map
    feature_map = {
        "url_length": float(raw_features["url_length"]["value"]),
        "hostname_length": float(raw_features["hostname_length"]["value"]),
        "path_length": float(path_len),
        "query_length": float(query_len),
        "dot_count": float(raw_features["dot_count"]["value"]),
        "hyphen_count": float(raw_features["hyphen_count"]["value"]),
        "digit_count": float(raw_features["digit_count"]["value"]),
        "special_character_count": float(raw_features["special_character_count"]["value"]),
        "subdomain_count": float(raw_features["subdomain_count"]["value"]),
        "is_ip_address": float(1 if raw_features["is_ip_address"]["value"] else 0),
        "is_https": float(1 if raw_features["is_https"]["value"] else 0),
        "suspicious_keywords": float(1 if raw_features["suspicious_keywords"]["value"] else 0),
        "url_entropy": float(raw_features["url_entropy"]["value"]),
        "domain_entropy": float(raw_features["domain_entropy"]["value"]),
        "presence_of_at": float(has_at),
        "presence_of_double_slash": float(has_double_slash)
    }

    # Extract in exact order
    return [feature_map[name] for name in FEATURE_NAMES]
