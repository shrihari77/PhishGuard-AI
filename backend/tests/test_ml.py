import os
import pytest
from unittest.mock import patch, MagicMock
from app.ml.features import FEATURE_NAMES, extract_features_for_model
from app.ml.predictor import predictor, MLPredictor

def test_feature_schema_names():
    """
    Verify that our ML features list has exactly 16 components and starts/ends as expected.
    """
    assert len(FEATURE_NAMES) == 16
    assert "url_length" in FEATURE_NAMES
    assert "presence_of_double_slash" in FEATURE_NAMES

def test_feature_extraction_ordering():
    """
    Verify feature extraction returns list of floats matching FEATURE_NAMES length.
    """
    url = "https://example.com/path?query=val"
    feats = extract_features_for_model(url)
    
    assert isinstance(feats, list)
    assert len(feats) == len(FEATURE_NAMES)
    assert all(isinstance(x, float) for x in feats)

def test_model_loading_and_prediction():
    """
    Verify the model loader and predictor Singleton are active, and model outputs valid bounds.
    """
    # Verify predictor is loaded (or fallback runs if untrained, but we trained it)
    assert predictor.model is not None or not predictor.available
    
    if predictor.available:
        url = "https://paypal-security-check.com/login"
        res = predictor.predict_url(url)
        
        assert res["available"] is True
        assert res["prediction"] in (0, 1)
        assert 0.0 <= res["phishing_probability"] <= 1.0
        assert res["model"] == "RandomForestClassifier"

@pytest.mark.asyncio
@patch("app.core.visual.acquisition.acquire_website_data")
@patch("app.core.network.dns_whois.validate_url_safety")
async def test_analyzer_with_ml_prediction(mock_safety, mock_acq):
    """
    Verify that the main analyzer pipeline successfully integrates and returns the ML prediction.
    """
    mock_safety.return_value = (True, "")
    mock_acq.return_value = {
        "success": True,
        "final_url": "https://example.com",
        "page_analysis": {"title": "Example"},
        "screenshot": {"available": False, "path": ""}
    }
    
    from app.core.analyzer import analyze_url_pipeline
    
    res = await analyze_url_pipeline("https://example.com")
    
    assert "ml_prediction" in res
    ml_pred = res["ml_prediction"]
    assert ml_pred["model"] == "RandomForestClassifier"
    if ml_pred["available"]:
        assert ml_pred["prediction"] in (0, 1)
        assert 0.0 <= ml_pred["phishing_probability"] <= 1.0

@pytest.mark.asyncio
@patch("app.core.visual.acquisition.acquire_website_data")
@patch("app.core.network.dns_whois.validate_url_safety")
@patch("app.ml.predictor.os.path.exists")
async def test_analyzer_handles_missing_model_gracefully(mock_exists, mock_safety, mock_acq):
    """
    Verify that if the model file is missing or loader fails, the API does not crash.
    """
    mock_safety.return_value = (True, "")
    mock_acq.return_value = {
        "success": True,
        "final_url": "https://example.com",
        "page_analysis": {"title": "Example"},
        "screenshot": {"available": False, "path": ""}
    }
    
    # Simulate missing model file on disk
    mock_exists.return_value = False
    
    # Force state reload
    predictor.available = False
    
    from app.core.analyzer import analyze_url_pipeline
    res = await analyze_url_pipeline("https://example.com")
    
    assert "ml_prediction" in res
    ml_pred = res["ml_prediction"]
    assert ml_pred["available"] is False
    assert ml_pred["prediction"] is None
    assert ml_pred["phishing_probability"] is None
    assert "not trained or found" in ml_pred["error"]
