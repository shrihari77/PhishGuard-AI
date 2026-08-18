import pytest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.db.models import Brand
from app.core.visual.brand_matcher import match_brand_candidate

# In-memory SQLite engine for localized unit testing
engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionTest = sessionmaker(bind=engine)

@pytest.fixture
def test_db():
    """
    Sets up an isolated in-memory database and seeds mock brand references.
    """
    Base.metadata.create_all(bind=engine)
    db = SessionTest()
    
    db.add(Brand(name="PayPal", domain="paypal.com"))
    db.add(Brand(name="Google", domain="google.com"))
    db.commit()
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)

@pytest.mark.asyncio
@patch("app.core.visual.brand_matcher.acquire_reference_brand_assets")
async def test_legitimate_official_domain_bypassed(mock_acquire, test_db):
    """
    Scanning the exact official brand domain (e.g. google.com) must NOT trigger phishing brand matching.
    """
    res = await match_brand_candidate("https://google.com", test_db)
    
    assert res["candidate_brand"] is None
    assert res["available"] is False
    mock_acquire.assert_not_called()

@pytest.mark.asyncio
@patch("app.core.visual.brand_matcher.acquire_reference_brand_assets")
async def test_brand_keyword_matched(mock_acquire, test_db):
    """
    Scanning a host containing a brand keyword (e.g. paypal-login-center.com) should match PayPal.
    """
    mock_acquire.return_value = True
    
    # Target URL impersonating PayPal
    res = await match_brand_candidate("https://paypal-login-center.net/home", test_db)
    
    assert res["candidate_brand"] == "PayPal"
    assert res["reference_domain"] == "paypal.com"
    # Ensure it triggers reference assets acquisition if missing
    mock_acquire.assert_called_once()

@pytest.mark.asyncio
@patch("app.core.visual.brand_matcher.acquire_reference_brand_assets")
async def test_unknown_brand_ignored(mock_acquire, test_db):
    """
    Scanning domains with no reference brand keywords (e.g. example-site.com) should return no matches.
    """
    res = await match_brand_candidate("https://example-site.com", test_db)
    
    assert res["candidate_brand"] is None
    assert res["available"] is False
    mock_acquire.assert_not_called()
