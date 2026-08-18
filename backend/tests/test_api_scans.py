import pytest
from unittest.mock import patch

def test_analyze_url_success(client):
    """
    Verify the scans endpoint responds with 200 OK and matches the expected schema.
    """
    mock_result = {
        "status": "COMPLETED",
        "url": "https://example.com",
        "registered_domain": "example.com",
        "url_features": {
            "is_https": {"value": True, "explanation": "Secure"},
            "url_length": {"value": 19, "explanation": "Length of URL"}
        },
        "domain_intelligence": {
            "available": True,
            "registrar": "Mock Registrar LLC",
            "age_days": 365
        },
        "dns_information": {
            "A": ["93.184.216.34"],
            "AAAA": [],
            "NS": [],
            "MX": [],
            "TXT_present": True
        },
        "https_information": {
            "https_enabled": True,
            "certificate_available": True,
            "certificate_valid": True
        },
        "page_analysis": {
            "title": "Example Domain",
            "forms": 0,
            "links": 1
        },
        "screenshot": {
            "available": True,
            "path": "/absolute/path/to/screenshot.png"
        },
        "ml_prediction": {
            "available": True,
            "prediction": 0,
            "phishing_probability": 0.05,
            "model": "RandomForestClassifier"
        },
        "brand_analysis": {
            "candidate_brand": "PayPal",
            "reference_domain": "paypal.com",
            "confidence": 85.0,
            "reasons": ["High visual similarity"]
        },
        "visual_similarity": {
            "available": True,
            "ssim_score": 0.85,
            "histogram_similarity": 0.82,
            "visual_similarity_score": 85.0,
            "interpretation": "High similarity"
        },
        "dom_similarity": {
            "available": True,
            "score": 80.0,
            "matched_features": [],
            "differences": []
        },
        "similarity_analysis": {
            "combined_score": 83.5,
            "interpretation": "High similarity"
        },
        "warnings": []
    }
    
    # Patch the async orchestrator inside app.api.scans module
    with patch("app.api.scans.analyze_url_pipeline", return_value=mock_result):
        response = client.post("/api/v1/analyze/url", json={"url": "https://example.com"})
        assert response.status_code == 200
        
        data = response.json()
        assert data["normalized_url"] == "https://example.com"
        assert data["domain"] == "example.com"
        assert data["analysis_status"] == "COMPLETED"
        assert "url_features" in data
        assert "domain_intelligence" in data
        assert "dns_information" in data
        assert "https_information" in data
        assert "page_analysis" in data
        assert "screenshot" in data
        assert "ml_prediction" in data
        assert "brand_analysis" in data
        assert "visual_similarity" in data
        assert "dom_similarity" in data
        assert "similarity_analysis" in data
        assert isinstance(data["warnings"], list)




def test_analyze_url_safety_rejection(client):
    """
    Verify the scans endpoint returns 400 Bad Request if the target URL is blocked by the SSRF validator.
    """
    mock_failed_result = {
        "status": "FAILED",
        "url": "http://127.0.0.1",
        "error": "Unsafe target IP: 127.0.0.1."
    }
    
    with patch("app.api.scans.analyze_url_pipeline", return_value=mock_failed_result):
        response = client.post("/api/v1/analyze/url", json={"url": "http://127.0.0.1"})
        assert response.status_code == 400
        data = response.json()
        assert "Unsafe target IP" in data["detail"]

def test_analyze_url_empty_request(client):
    """
    Verify the scans endpoint returns 422 Unprocessable Entity or 400 for empty request inputs.
    """
    # Empty url field validation
    response = client.post("/api/v1/analyze/url", json={"url": ""})
    assert response.status_code == 400
    assert "URL cannot be empty" in response.json()["detail"]

def test_analyze_url_internal_error(client):
    """
    Verify internal exceptions are caught and masked with a generic 500 error description.
    """
    with patch("app.api.scans.analyze_url_pipeline", side_effect=ValueError("Database error details")):
        response = client.post("/api/v1/analyze/url", json={"url": "https://example.com"})
        assert response.status_code == 500
        data = response.json()
        assert "unexpected internal error" in data["detail"]
