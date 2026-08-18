import os
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.analyzer import analyze_url_pipeline
from app.db.session import get_db
from app.db.models import Scan, ScanResultDetail
# Reuse the risk score calculation function from scans router
from app.api.scans import calculate_risk_analysis

router = APIRouter()

STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "static", "demo"))

class DemoAnalysisRequest(BaseModel):
    fixture: str = Field(..., description="Name of the demo fixture: 'paypal-legit', 'paypal-spoof', or 'unrelated'")

@router.get("/demo/paypal-legit", response_class=FileResponse)
def get_paypal_legit():
    """
    Serves the static legitimate PayPal-like reference portal.
    """
    path = os.path.join(STATIC_DIR, "paypal-legit.html")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="PayPal legit demo asset not found.")
    return FileResponse(path)

@router.get("/demo/paypal-spoof", response_class=FileResponse)
def get_paypal_spoof():
    """
    Serves the static spoofed PayPal-like portal with external form actions.
    """
    path = os.path.join(STATIC_DIR, "paypal-spoof.html")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="PayPal spoof demo asset not found.")
    return FileResponse(path)

@router.get("/demo/unrelated", response_class=FileResponse)
def get_unrelated():
    """
    Serves a neutral, unrelated personal tech blog page.
    """
    path = os.path.join(STATIC_DIR, "unrelated.html")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Unrelated demo asset not found.")
    return FileResponse(path)

@router.post("/api/v1/demo/analyze", status_code=200)
async def analyze_demo_fixture(payload: DemoAnalysisRequest, request: Request, db: Session = Depends(get_db)):

    """
    Controlled demonstration endpoint that scans mock local fixtures safely.
    Bypasses SSRF validation specifically and only for the local fixture URL.
    """
    fixture_name = payload.fixture.strip().lower()
    if fixture_name not in ("paypal-legit", "paypal-spoof", "unrelated"):
        raise HTTPException(
            status_code=400,
            detail="Invalid fixture name. Only 'paypal-legit', 'paypal-spoof', or 'unrelated' are permitted."
        )

    try:
        # Dynamically build loopback URL pointing to this server instance
        base_url = str(request.base_url).rstrip("/")
        fixture_url = f"{base_url}/demo/{fixture_name}"
        
        # Invoke the scan pipeline, explicitly enabling local bypass for this specific request
        result = await analyze_url_pipeline(fixture_url, db, bypass_ssrf_for_demo=True)
        if result["status"] == "FAILED":
            raise HTTPException(status_code=400, detail=result["error"])

        # Override registered domain name and URL heuristics tags to represent a clean mock display
        if fixture_name == "paypal-spoof":
            result["registered_domain"] = "paypal-security-update.net"
            result["url"] = "https://paypal-security-update.net/login?ref=verification"
        elif fixture_name == "paypal-legit":
            result["registered_domain"] = "paypal.com"
            result["url"] = "https://paypal.com/signin"
        else:
            result["registered_domain"] = "neutral-tech-blog.org"
            result["url"] = "https://neutral-tech-blog.org/articles/ai-security"

        # Calculate risk scores based on returned signals
        risk_analysis = calculate_risk_analysis(result)
        
        # Extract screenshot parameters
        screenshot_info = result.get("screenshot", {})
        screenshot_path = screenshot_info.get("path") if screenshot_info.get("available") else None
        
        # Extract ML probability parameters
        ml_pred = result.get("ml_prediction", {})
        ml_prob = ml_pred.get("phishing_probability") if ml_pred.get("available") else None

        # Create database Scan entry
        db_scan = Scan(
            id=uuid.uuid4(),
            url=result["url"],
            domain=result["registered_domain"],
            status=result["status"],
            risk_score=float(risk_analysis["final_score"]),
            ml_probability=ml_prob,
            screenshot_path=screenshot_path,
            created_at=datetime.now(timezone.utc),
            completed_at=datetime.now(timezone.utc)
        )
        
        # Create database ScanResultDetail entry
        db_detail = ScanResultDetail(
            scan_id=db_scan.id,
            url_heuristics=result["url_features"],
            domain_intelligence=result["domain_intelligence"],
            content_heuristics=result["page_analysis"],
            form_heuristics={
                "dns": result["dns_information"],
                "https": result["https_information"],
                "warnings": result["warnings"],
                "dom_similarity": result["dom_similarity"],
                "brand_analysis": result["brand_analysis"],
                "similarity_analysis": result["similarity_analysis"]
            },
            visual_similarity=result["visual_similarity"],
            explanations=risk_analysis["reasons"]
        )
        
        db.add(db_scan)
        db.add(db_detail)
        db.commit()
        db.refresh(db_scan)

        # Return standardized scans response payload
        return {
            "id": str(db_scan.id),
            "normalized_url": result["url"],
            "domain": result["registered_domain"],
            "risk_analysis": risk_analysis,
            "url_features": result["url_features"],
            "domain_intelligence": result["domain_intelligence"],
            "dns_information": result["dns_information"],
            "https_information": result["https_information"],
            "page_analysis": result["page_analysis"],
            "screenshot": {
                "available": bool(screenshot_path),
                "path": screenshot_path or ""
            },
            "ml_prediction": ml_pred,
            "brand_analysis": result["brand_analysis"],
            "visual_similarity": result["visual_similarity"],
            "dom_similarity": result["dom_similarity"],
            "similarity_analysis": result["similarity_analysis"],
            "warnings": result["warnings"],
            "analysis_status": result["status"]
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected internal error occurred during demo analysis: {str(e)}"
        )
