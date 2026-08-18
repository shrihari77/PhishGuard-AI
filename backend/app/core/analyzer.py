import uuid
import os
from urllib.parse import urlparse
import tldextract
from sqlalchemy.orm import Session

from app.core.heuristics.url_rules import analyze_url_features
from app.core.network.dns_whois import (
    validate_url_safety,
    query_dns_records,
    check_ssl_certificate,
    query_rdap_info
)
from app.core.visual.acquisition import acquire_website_data
from app.ml.predictor import predictor

# Phase 6 Brand and Similarity imports
from app.core.visual.brand_matcher import match_brand_candidate
from app.core.visual.similarity import calculate_visual_similarity
from app.core.visual.dom_similarity import calculate_dom_similarity

async def analyze_url_pipeline(url: str, db: Session = None, bypass_ssrf_for_demo: bool = False) -> dict:
    """
    Orchestrates the entire multi-signal URL, domain, and web page analysis.
    Verifies URL safety first, then runs heuristics, DNS, SSL, RDAP,
    Playwright browser acquisition, Random Forest ML inference, and 
    Visual/DOM Brand similarity comparisons.
    """
    scan_id_str = str(uuid.uuid4())
    
    # 1. Safe URL validation (SSRF Protection)
    print("[SERVER LOG] Starting SSRF safety check...")
    if bypass_ssrf_for_demo:
        is_safe, reason = True, ""
    else:
        is_safe, reason = validate_url_safety(url)
        
    print(f"[SERVER LOG] Safety check done. Safe={is_safe}")
    if not is_safe:
        return {
            "status": "FAILED",
            "url": url,
            "error": reason,
            "url_features": {},
            "domain_intelligence": {},
            "dns_information": {},
            "https_information": {},
            "page_analysis": {},
            "screenshot": {"available": False, "path": ""},
            "ml_prediction": {
                "available": False,
                "prediction": None,
                "phishing_probability": None,
                "model": "RandomForestClassifier",
                "error": f"Safety check rejected URL: {reason}"
            },
            "brand_analysis": {
                "candidate_brand": None,
                "reference_domain": None,
                "confidence": 0.0,
                "reasons": []
            },
            "visual_similarity": {
                "available": False,
                "reason": f"Safety check rejected URL: {reason}"
            },
            "dom_similarity": {
                "available": False,
                "reason": f"Safety check rejected URL: {reason}"
            },
            "similarity_analysis": {
                "combined_score": 0.0,
                "interpretation": "Scan aborted for security reasons."
            },
            "warnings": [f"Safety check rejected URL: {reason}"]
        }
    
    # 2. Extract basic domain parts
    parsed = urlparse(url)
    hostname = parsed.hostname or ""
    extracted = tldextract.extract(url)
    registered_domain = extracted.registered_domain or hostname

    # 3. Extract URL heuristics
    print("[SERVER LOG] Starting URL heuristics extraction...")
    url_features = analyze_url_features(url)
    print("[SERVER LOG] URL heuristics done.")
    
    # 4. Fetch DNS records
    print("[SERVER LOG] Starting DNS records query...")
    dns_info = query_dns_records(registered_domain)
    print("[SERVER LOG] DNS records query done.")
    
    # 5. Check HTTPS certificate details
    print("[SERVER LOG] Starting HTTPS SSL certificate check...")
    https_info = check_ssl_certificate(hostname)
    print("[SERVER LOG] HTTPS SSL check done.")
    
    # 6. Fetch RDAP registration info
    print("[SERVER LOG] Starting RDAP registration query...")
    rdap_info = await query_rdap_info(registered_domain)
    print("[SERVER LOG] RDAP query done.")
    
    # 7. Render website safely via Playwright
    print("[SERVER LOG] Starting Playwright website acquisition...")
    acquisition_result = await acquire_website_data(url, scan_id_str=scan_id_str, bypass_ssrf_for_demo=bypass_ssrf_for_demo)
    print("[SERVER LOG] Playwright website acquisition done.")

    
    # 8. Machine Learning prediction
    print("[SERVER LOG] Starting Machine Learning prediction...")
    ml_prediction = predictor.predict_url(url)
    print("[SERVER LOG] ML prediction done.")
    
    # 9. Visual and DOM Similarity Engine (Phase 6)
    brand_analysis = {
        "candidate_brand": None,
        "reference_domain": None,
        "confidence": 0.0,
        "reasons": []
    }
    visual_similarity = {
        "available": False,
        "reason": "Reference brand comparison bypassed (no DB session)."
    }
    dom_similarity = {
        "available": False,
        "reason": "Reference brand comparison bypassed (no DB session)."
    }
    similarity_analysis = {
        "combined_score": 0.0,
        "interpretation": "No reference comparison performed."
    }

    if db is not None and acquisition_result["success"]:
        print("[SERVER LOG] Querying Brand Matcher for candidates...")
        brand_match = await match_brand_candidate(url, db)
        if brand_match.get("available", False):
            print(f"[SERVER LOG] Brand matched: {brand_match['candidate_brand']}. Running comparison...")
            
            # Read reference HTML
            ref_html = ""
            ref_html_path = brand_match.get("ref_html_path")
            if ref_html_path and os.path.exists(ref_html_path):
                with open(ref_html_path, "r", encoding="utf-8") as f:
                    ref_html = f.read()

            # A. Visual Similarity
            target_screenshot = acquisition_result["screenshot"].get("path")
            ref_screenshot = brand_match.get("ref_screenshot_path")
            
            visual_res = calculate_visual_similarity(target_screenshot, ref_screenshot)
            
            # B. DOM Similarity
            target_html = acquisition_result.get("html_source", "")
            dom_res = calculate_dom_similarity(target_html, ref_html)
            
            if visual_res.get("available") and dom_res.get("available"):
                visual_similarity = visual_res
                dom_similarity = dom_res
                
                # Combined score: 70% Visual + 30% DOM
                vis_score = visual_res["visual_similarity_score"]
                d_score = dom_res["score"]
                combined_score = round((0.70 * vis_score) + (0.30 * d_score), 2)
                
                similarity_analysis = {
                    "combined_score": combined_score,
                    "interpretation": visual_res["interpretation"]
                }
                
                # Brand matching explanations
                reasons = ["Brand keyword detected in hostname."]
                if vis_score >= 80.0:
                    reasons.append("High visual similarity detected.")
                if d_score >= 75.0:
                    reasons.append("Similar page DOM structure layout.")
                if acquisition_result["page_analysis"].get("external_login_submission", False):
                    reasons.append("Credential form submission targeted externally.")
                    
                brand_analysis = {
                    "candidate_brand": brand_match["candidate_brand"],
                    "reference_domain": brand_match["reference_domain"],
                    "confidence": combined_score,
                    "reasons": reasons
                }
            else:
                visual_similarity = visual_res
                dom_similarity = dom_res
                similarity_analysis = {
                    "combined_score": 0.0,
                    "interpretation": f"Error running similarity: VisualAvailable={visual_res.get('available')}, DOMAvailable={dom_res.get('available')}"
                }
        else:
            visual_similarity = {
                "available": False,
                "reason": brand_match.get("reason", "No brand candidate matched.")
            }
            dom_similarity = {
                "available": False,
                "reason": brand_match.get("reason", "No brand candidate matched.")
            }

    # 10. Generate structured warnings/evidence based on features
    warnings = []
    page_analysis = acquisition_result.get("page_analysis", {})
    
    # Check Scheme/HTTPS
    if url_features["scheme"]["value"] != "https":
        warnings.append({
            "feature": "insecure_scheme",
            "value": True,
            "explanation": "The URL does not use the secure HTTPS protocol."
        })
    elif not https_info.get("certificate_valid", False):
        warnings.append({
            "feature": "invalid_certificate",
            "value": True,
            "explanation": f"HTTPS is enabled but the SSL certificate is invalid or untrusted. Error: {https_info.get('error')}"
        })
    
    # Check IP hostname
    if url_features["is_ip_address"]["value"]:
        warnings.append({
            "feature": "ip_hostname",
            "value": True,
            "explanation": "The URL contains a raw IP address as the hostname instead of a standard domain name."
        })

    # Check Suspicious Keywords
    if url_features["suspicious_keywords"]["value"]:
        warnings.append({
            "feature": "suspicious_keywords",
            "value": True,
            "explanation": url_features["suspicious_keywords"]["explanation"]
        })

    # Check for external credential submissions (Login Form Analysis)
    if page_analysis.get("external_login_submission", False):
        warnings.append({
            "feature": "external_credential_submission",
            "value": True,
            "explanation": "Credential form submits to an external domain instead of the registered host."
        })

    # Check Domain Age (WHOIS/RDAP)
    if rdap_info.get("available", False):
        age_days = rdap_info.get("age_days")
        if age_days is not None and age_days < 30:
            warnings.append({
                "feature": "newly_registered_domain",
                "value": True,
                "explanation": f"The domain is newly registered ({age_days} days ago). Phishing sites frequently use newly registered domains."
            })
    else:
        warnings.append({
            "feature": "registration_data_missing",
            "value": True,
            "explanation": f"Domain registration intelligence is unavailable. Reason: {rdap_info.get('reason', 'Unknown error')}"
        })

    # Check Playwright Browser errors
    if not acquisition_result["success"]:
        warnings.append({
            "feature": "rendering_failure",
            "value": True,
            "explanation": f"Page acquisition warning: {acquisition_result['error']}"
        })
    else:
        # Check if final URL redirected to a different registered domain
        final_url = acquisition_result["final_url"]
        final_extracted = tldextract.extract(final_url)
        if final_extracted.registered_domain != registered_domain:
            warnings.append({
                "feature": "cross_domain_redirect",
                "value": True,
                "explanation": f"The URL redirected to a different registered domain: {final_extracted.registered_domain}"
            })

    # Compile finalized schema
    return {
        "status": "FAILED" if not acquisition_result["success"] and not is_safe else "COMPLETED",
        "url": url,
        "hostname": hostname,
        "registered_domain": registered_domain,
        "url_features": url_features,
        "domain_intelligence": rdap_info,
        "dns_information": dns_info,
        "https_information": https_info,
        "page_analysis": page_analysis,
        "screenshot": acquisition_result["screenshot"],
        "ml_prediction": ml_prediction,
        "brand_analysis": brand_analysis,
        "visual_similarity": visual_similarity,
        "dom_similarity": dom_similarity,
        "similarity_analysis": similarity_analysis,
        "warnings": warnings
    }
