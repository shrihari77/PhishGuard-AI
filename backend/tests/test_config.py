from app.config import settings

def test_settings_loading():
    """
    Test that default settings are loaded correctly.
    """
    assert settings.PROJECT_NAME == "PhishGuard AI"
    assert settings.VERSION == "0.1.0"
    assert settings.API_V1_STR == "/api"
    assert isinstance(settings.BACKEND_CORS_ORIGINS, list)
    assert settings.sync_database_url is not None
