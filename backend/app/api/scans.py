import os
import csv
import json
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fpdf import FPDF

from app.core.analyzer import analyze_url_pipeline
from app.db.session import get_db
from app.db.models import Scan, ScanResultDetail, Report

router = APIRouter()

class URLAnalysisRequest(BaseModel):
    url: str = Field(..., description="The URL to analyze for phishing characteristics")

def calculate_risk_analysis(result: dict) -> dict:
    """
    Calibrated threat risk scoring engine.
    Calculates a score between 0 and 100 based on strictly normalized weights:
    - ML probability: max 30 points
    - Visual similarity: max 20 points
    - DOM similarity: max 15 points
    - SSL/certificate status: max 15 points
    - Domain registration: max 10 points
    - URL heuristics/IP presence: max 10 points
    """
    ml_val = 0.0
    visual_val = 0.0
    dom_val = 0.0
    ssl_val = 0.0
    domain_val = 0.0
    url_val = 0.0
    explanations = []

    # 1. Machine Learning Phishing Probability (Max 30 pts)
    ml_pred = result.get("ml_prediction", {})
    if ml_pred.get("available", False):
        prob = ml_pred.get("phishing_probability", 0.0)
        ml_val = round(prob * 30, 2)
        if prob > 0.50:
            explanations.append("High phishing probability from the ML classifier")
        else:
            explanations.append("Low threat probability assigned by ML classifier")

    # 2. Visual Similarity (Max 20 pts)
    brand_anal = result.get("brand_analysis", {})
    visual_sim = result.get("visual_similarity", {})
    if brand_anal.get("candidate_brand") and visual_sim.get("available", False):
        vis_score = visual_sim.get("visual_similarity_score", 0.0)
        visual_val = round((vis_score / 100.0) * 20, 2)
        if vis_score >= 80.0:
            explanations.append(f"High visual similarity to the matched reference brand: {brand_anal.get('candidate_brand')}")
        elif vis_score >= 50.0:
            explanations.append(f"Moderate visual similarity layout to {brand_anal.get('candidate_brand')}")
    else:
        # If visual similarity is not run or unavailable
        pass

    # 3. DOM Similarity (Max 15 pts)
    dom_sim = result.get("dom_similarity", {})
    if brand_anal.get("candidate_brand") and dom_sim.get("available", False):
        score_val = dom_sim.get("score", 0.0)
        dom_val = round((score_val / 100.0) * 15, 2)
        if score_val >= 75.0:
            explanations.append("Similar page structural DOM tag distribution")

    # 4. SSL / HTTPS Signals (Max 15 pts)
    url_feats = result.get("url_features", {})
    https_info = result.get("https_information", {})
    if url_feats.get("scheme", {}).get("value") != "https":
        ssl_val = 15.0
        explanations.append("Insecure connection (uses HTTP instead of secure HTTPS)")
    elif not https_info.get("certificate_valid", False):
        ssl_val = 15.0
        explanations.append("SSL/TLS certificate validation failed or issuer untrusted")
    elif not https_info.get("hostname_match", True):
        ssl_val = 10.0
        explanations.append("HTTPS is enabled but certificate common name does not match host")

    # 5. Domain Age / Registration (Max 10 pts)
    rdap_info = result.get("domain_intelligence", {})
    if rdap_info.get("available", False):
        age = rdap_info.get("age_days")
        if age is not None:
            if age < 30:
                domain_val = 10.0
                explanations.append("Domain registration intelligence indicates elevated risk (newly registered <30 days)")
            elif age < 180:
                domain_val = 5.0
                explanations.append("Domain is relatively new (<6 months)")
    else:
        # Missing RDAP is a slight risk contributor
        domain_val = 5.0
        explanations.append("Domain registration WHOIS/RDAP details are unavailable")

    # 6. URL Heuristics & IP Flags (Max 10 pts)
    url_risk_factor = 0.0
    if url_feats.get("is_ip_address", {}).get("value", False):
        url_risk_factor += 0.6
        explanations.append("Hostname is a raw IP address, typical of bypass links")
    if url_feats.get("suspicious_keywords", {}).get("value", False):
        url_risk_factor += 0.4
        explanations.append(f"Suspicious brand keywords detected in URL path or hostname")
    
    url_val = round(min(url_risk_factor, 1.0) * 10, 2)

    # Check for external credential submissions (Login Form Analysis)
    page_anal = result.get("page_analysis", {})
    if page_anal.get("external_login_submission", False):
        # Add slight boost or explanation (visual/DOM already covers forms)
        explanations.append("Credential login form submits to an external domain")

    # Sum final scores
    final_score = round(ml_val + visual_val + dom_val + ssl_val + domain_val + url_val, 2)
    final_score_clamped = min(max(final_score, 0.0), 100.0)

    # Risk level thresholding
    if final_score_clamped <= 34.0:
        risk_level = "LOW RISK"
    elif final_score_clamped <= 69.0:
        risk_level = "MEDIUM RISK"
    else:
        risk_level = "HIGH RISK"

    return {
        "final_score": final_score_clamped,
        "risk_level": risk_level,
        "risk_breakdown": {
            "ml": ml_val,
            "visual_similarity": visual_val,
            "dom_similarity": dom_val,
            "ssl": ssl_val,
            "domain": domain_val,
            "url_heuristics": url_val
        },
        "risk_explanations": explanations
    }

@router.post("/v1/analyze/url", status_code=200)
async def analyze_url(payload: URLAnalysisRequest, db: Session = Depends(get_db)):
    """
    Analyzes a URL for phishing characteristics, calculates risk scores, 
    evaluates visual brand similarities, and saves scan records to the database.
    """
    target_url = payload.url.strip()
    if not target_url:
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    try:
        # Pass db session for reference brand matching & SSIM
        result = await analyze_url_pipeline(target_url, db)
        if result["status"] == "FAILED":
            raise HTTPException(status_code=400, detail=result["error"])
        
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
            url=target_url,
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
            explanations=risk_analysis["risk_explanations"]
        )
        
        db.add(db_scan)
        db.add(db_detail)
        db.commit()
        db.refresh(db_scan)
        
        # Prepare response schema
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
            detail=f"An unexpected internal error occurred during website analysis: {str(e)}"
        )

@router.get("/v1/scans", status_code=200)
def get_scan_history(db: Session = Depends(get_db)):
    """
    Returns history of previously completed scans, ordered by creation date descending.
    """
    scans = db.query(Scan).order_by(Scan.created_at.desc()).all()
    return [
        {
            "id": str(scan.id),
            "url": scan.url,
            "domain": scan.domain,
            "status": scan.status,
            "risk_score": scan.risk_score,
            "ml_probability": scan.ml_probability,
            "created_at": scan.created_at.isoformat() if scan.created_at else None
        }
        for scan in scans
    ]

@router.get("/v1/scans/{scan_id}", status_code=200)
def get_scan_details(scan_id: str, db: Session = Depends(get_db)):
    """
    Retrieves full metrics and parameters for a single scan ID.
    """
    try:
        scan_uuid = uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID format.")

    scan = db.query(Scan).filter(Scan.id == scan_uuid).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan record not found.")

    detail = scan.detail
    form_data = detail.form_heuristics if (detail and detail.form_heuristics) else {}
    dns_info = form_data.get("dns", {})
    https_info = form_data.get("https", {})
    warnings = form_data.get("warnings", [])
    
    dom_similarity = form_data.get("dom_similarity", {"available": False, "reason": "No data persisted."})
    brand_analysis = form_data.get("brand_analysis", {"candidate_brand": None, "available": False})
    similarity_analysis = form_data.get("similarity_analysis", {"combined_score": 0.0, "interpretation": "No data persisted."})
    visual_similarity = detail.visual_similarity if detail else {"available": False, "reason": "No data persisted."}

    # Recalculate or map breakdown variables safely for display
    risk_analysis = calculate_risk_analysis({
        "ml_prediction": {
            "available": scan.ml_probability is not None,
            "phishing_probability": scan.ml_probability
        },
        "url_features": detail.url_heuristics if detail else {},
        "https_information": https_info,
        "domain_intelligence": detail.domain_intelligence if detail else {},
        "brand_analysis": brand_analysis,
        "visual_similarity": visual_similarity,
        "dom_similarity": dom_similarity,
        "page_analysis": detail.content_heuristics if detail else {}
    })

    return {
        "id": str(scan.id),
        "normalized_url": scan.url,
        "domain": scan.domain,
        "analysis_status": scan.status,
        "risk_analysis": risk_analysis,
        "url_features": detail.url_heuristics if detail else {},
        "domain_intelligence": detail.domain_intelligence if detail else {},
        "dns_information": dns_info,
        "https_information": https_info,
        "page_analysis": detail.content_heuristics if detail else {},
        "screenshot": {
            "available": bool(scan.screenshot_path),
            "path": scan.screenshot_path or ""
        },
        "ml_prediction": {
            "available": scan.ml_probability is not None,
            "prediction": 1 if (scan.ml_probability is not None and scan.ml_probability > 0.50) else 0 if scan.ml_probability is not None else None,
            "phishing_probability": scan.ml_probability,
            "model": "RandomForestClassifier"
        },
        "brand_analysis": brand_analysis,
        "visual_similarity": visual_similarity,
        "dom_similarity": dom_similarity,
        "similarity_analysis": similarity_analysis,
        "warnings": warnings
    }

@router.get("/v1/scans/{scan_id}/similarity", status_code=200)
def get_scan_similarity_metrics(scan_id: str, db: Session = Depends(get_db)):
    """
    Exposes a focused endpoint for visual and DOM brand similarity comparison metrics.
    """
    details = get_scan_details(scan_id, db)
    return {
        "id": details["id"],
        "brand_analysis": details["brand_analysis"],
        "visual_similarity": details["visual_similarity"],
        "dom_similarity": details["dom_similarity"],
        "similarity_analysis": details["similarity_analysis"]
    }

@router.get("/v1/scans/{scan_id}/screenshot")
def get_screenshot(scan_id: str, db: Session = Depends(get_db)):
    """
    Safely streams the screenshot PNG file over HTTP without exposing the internal filesystem path.
    """
    try:
        scan_uuid = uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID format.")

    scan = db.query(Scan).filter(Scan.id == scan_uuid).first()
    if not scan or not scan.screenshot_path:
        raise HTTPException(status_code=404, detail="Screenshot is not available for this scan.")

    if not os.path.exists(scan.screenshot_path):
        raise HTTPException(status_code=404, detail="Screenshot file was not found on the server.")

    return FileResponse(scan.screenshot_path, media_type="image/png")

@router.get("/v1/scans/{scan_id}/reference_screenshot")
def get_reference_screenshot(scan_id: str, db: Session = Depends(get_db)):
    """
    Safely streams the official reference brand screenshot associated with a completed scan ID.
    """
    try:
        scan_uuid = uuid.UUID(scan_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scan ID format.")

    scan = db.query(Scan).filter(Scan.id == scan_uuid).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan record not found.")

    detail = scan.detail
    form_data = detail.form_heuristics if (detail and detail.form_heuristics) else {}
    brand_analysis = form_data.get("brand_analysis", {})
    candidate_brand = brand_analysis.get("candidate_brand")
    
    if not candidate_brand:
        raise HTTPException(status_code=404, detail="No reference brand matched for this scan.")
        
    # Query brand details
    from app.db.models import Brand
    brand = db.query(Brand).filter(Brand.name == candidate_brand).first()
    if not brand or not brand.reference_screenshot_path:
        raise HTTPException(status_code=404, detail="Reference screenshot is not available.")

    if not os.path.exists(brand.reference_screenshot_path):
        raise HTTPException(status_code=404, detail="Reference screenshot file was not found on the server.")

    return FileResponse(brand.reference_screenshot_path, media_type="image/png")

@router.get("/v1/scans/{scan_id}/report", status_code=200)
def download_scan_report(scan_id: str, format: str = Query("json", pattern="^(json|csv|pdf)$"), db: Session = Depends(get_db)):

    """
    Generates and downloads threat intelligence scan reports in JSON, CSV, or PDF formats.
    Saves metadata about the generated report in the database using the Report model.
    """
    details = get_scan_details(scan_id, db)
    
    # Ensure reports directory exists
    reports_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "reports"))
    os.makedirs(reports_dir, exist_ok=True)
    
    file_name = f"report_{scan_id}.{format}"
    file_path = os.path.join(reports_dir, file_name)
    
    try:
        if format == "json":
            # 1. JSON Report
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(details, f, indent=2)
            media_type = "application/json"
            
        elif format == "csv":
            # 2. CSV Report (flatten key indicators)
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Scan ID", "URL", "Domain", "Risk Score", "Risk Level", 
                    "ML Probability", "Registrar", "Age (Days)", "SSL CN", "SSL Valid",
                    "Forms Count", "Links Count", "Matched Brand", "DOM Similarity (%)", "Warnings"
                ])
                
                # Warnings list
                warnings_txt = "; ".join([w.get("explanation", "") for w in details.get("warnings", [])])
                
                writer.writerow([
                    details["id"],
                    details["normalized_url"],
                    details["domain"],
                    details["risk_analysis"]["final_score"],
                    details["risk_analysis"]["risk_level"],
                    details["ml_prediction"].get("phishing_probability"),
                    details["domain_intelligence"].get("registrar"),
                    details["domain_intelligence"].get("age_days"),
                    details["https_information"].get("subject_cn"),
                    details["https_information"].get("certificate_valid"),
                    details["page_analysis"].get("forms"),
                    details["page_analysis"].get("links"),
                    details["brand_analysis"].get("candidate_brand"),
                    details["dom_similarity"].get("score"),
                    warnings_txt
                ])
            media_type = "text/csv"
            
        elif format == "pdf":
            # 3. PDF Report using fpdf2
            pdf = FPDF()
            pdf.add_page()
            
            # Title banner
            pdf.set_fill_color(0, 48, 135) # Dark Blue
            pdf.rect(0, 0, 210, 40, "F")
            
            pdf.set_y(15)
            pdf.set_font("Helvetica", "B", 18)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(0, 10, "PHISHGUARD AI - SCAN THREAT REPORT", ln=1, align="C")
            
            pdf.set_y(45)
            pdf.set_text_color(0, 0, 0)
            
            # Metadata Box
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, "Scan Overview", ln=1)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(50, 6, f"Target URL:", border=0)
            pdf.cell(0, 6, details["normalized_url"], border=0, ln=1)
            pdf.cell(50, 6, f"Registered Domain:", border=0)
            pdf.cell(0, 6, details["domain"], border=0, ln=1)
            pdf.cell(50, 6, f"Scan Timestamp:", border=0)
            pdf.cell(0, 6, datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), border=0, ln=1)
            
            pdf.ln(5)
            
            # Score verdict
            score = details["risk_analysis"]["final_score"]
            level = details["risk_analysis"]["risk_level"]
            
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, "Threat Verdict", ln=1)
            
            # Color code based on risk level
            if level == "HIGH RISK":
                pdf.set_fill_color(252, 232, 230)
                pdf.set_text_color(197, 34, 31)
            elif level == "MEDIUM RISK":
                pdf.set_fill_color(254, 243, 199)
                pdf.set_text_color(180, 83, 9)
            else:
                pdf.set_fill_color(230, 244, 234)
                pdf.set_text_color(19, 115, 51)
                
            pdf.cell(0, 12, f"  {level}  (Score: {score}/100)", border=1, ln=1, fill=True)
            pdf.set_text_color(0, 0, 0)
            
            pdf.ln(5)
            
            # Risk Signals table
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 8, "Phishing Signals Breakdown", ln=1)
            
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(60, 6, "Security Layer", border=1)
            pdf.cell(60, 6, "Weight Score Contribution", border=1, ln=1)
            pdf.set_font("Helvetica", "", 9)
            
            breakdown = details["risk_analysis"]["risk_breakdown"]
            pdf.cell(60, 6, "ML URL Prediction", border=1)
            pdf.cell(60, 6, f"{breakdown['ml']} / 30", border=1, ln=1)
            pdf.cell(60, 6, "Visual Screenshot Similarity", border=1)
            pdf.cell(60, 6, f"{breakdown['visual_similarity']} / 20", border=1, ln=1)
            pdf.cell(60, 6, "DOM Layout Similarity", border=1)
            pdf.cell(60, 6, f"{breakdown['dom_similarity']} / 15", border=1, ln=1)
            pdf.cell(60, 6, "SSL Certificate Handshake", border=1)
            pdf.cell(60, 6, f"{breakdown['ssl']} / 15", border=1, ln=1)
            pdf.cell(60, 6, "Domain Age / Registrations", border=1)
            pdf.cell(60, 6, f"{breakdown['domain']} / 10", border=1, ln=1)
            pdf.cell(60, 6, "URL Heuristic Keywords", border=1)
            pdf.cell(60, 6, f"{breakdown['url_heuristics']} / 10", border=1, ln=1)
            
            pdf.ln(5)
            
            # Warnings
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 8, "Flagged Threat Warnings", ln=1)
            pdf.set_font("Helvetica", "", 9)
            
            warnings = details.get("warnings", [])
            if not warnings:
                pdf.cell(0, 6, "  No severe threat anomalies identified.", border=0, ln=1)
            else:
                for w in warnings:
                    pdf.multi_cell(0, 6, f"  * {w.get('explanation')}", border=0)
            
            pdf.output(file_path)
            media_type = "application/pdf"
            
        # Create database entry for Report tracking
        from app.db.models import Scan
        scan_uuid = uuid.UUID(scan_id)
        db_report = Report(
            id=uuid.uuid4(),
            scan_id=scan_uuid,
            report_type=format.upper(),
            file_path=file_path,
            created_at=datetime.now(timezone.utc)
        )
        db.add(db_report)
        db.commit()
        
        return FileResponse(
            file_path,
            media_type=media_type,
            filename=file_name
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate {format.upper()} report. Details: {str(e)}"
        )
