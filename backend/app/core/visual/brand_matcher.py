import os
import sys
import uuid
import hashlib
from urllib.parse import urlparse
from sqlalchemy.orm import Session

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))

from app.db.models import Brand
from app.core.visual.acquisition import acquire_website_data
from app.core.network.dns_whois import validate_url_safety

REFERENCE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "reference_brands"))
os.makedirs(REFERENCE_DIR, exist_ok=True)

async def acquire_reference_brand_assets(brand: Brand, db: Session) -> bool:
    """
    Safely navigates to the official brand domain via Playwright,
    captures its screenshot/DOM, and updates the database cache.
    """
    official_url = f"https://{brand.domain}"
    
    # 1. Enforce SSRF and safety check before requesting official sites
    is_safe, reason = validate_url_safety(official_url)
    if not is_safe:
        print(f"[BRAND MATCHER] Safety check failed for official domain {official_url}: {reason}")
        return False

    print(f"[BRAND MATCHER] Dynamic crawler acquiring assets for {brand.name} ({official_url})...")
    
    try:
        # 2. Acquire website data safely using Playwright
        acq = await acquire_website_data(official_url, scan_id_str=f"ref-acquire-{brand.name.lower()}")
        if not acq["success"]:
            print(f"[BRAND MATCHER] Playwright failed to acquire {official_url}: {acq['error']}")
            return False

        # 3. Path configurations
        screenshot_filename = f"{brand.name.lower()}_ref.png"
        html_filename = f"{brand.name.lower()}_ref.html"
        
        screenshot_dest = os.path.join(REFERENCE_DIR, screenshot_filename)
        html_dest = os.path.join(REFERENCE_DIR, html_filename)

        # 4. Save screenshots locally
        temp_screenshot = acq["screenshot"]["path"]
        if temp_screenshot and os.path.exists(temp_screenshot):
            # Move or write screenshot to reference brands folder
            import shutil
            shutil.copy(temp_screenshot, screenshot_dest)
        else:
            print("[BRAND MATCHER] Playwright screenshot is missing.")
            return False

        # 5. Save HTML content locally
        html_content = acq["page_analysis"].get("html_source", "")
        with open(html_dest, "w", encoding="utf-8") as f:
            f.write(html_content)

        # 6. Calculate DOM Hash (SHA-256)
        dom_hash = hashlib.sha256(html_content.encode("utf-8")).hexdigest()

        # 7. Update database record
        brand.reference_screenshot_path = screenshot_dest
        brand.reference_dom_hash = dom_hash
        db.commit()
        
        print(f"[BRAND MATCHER] Successfully acquired and cached assets for reference brand: {brand.name}")
        return True
    except Exception as e:
        print(f"[BRAND MATCHER] Exception in dynamic acquisition of {brand.name}: {str(e)}")
        return False

async def match_brand_candidate(target_url: str, db: Session) -> dict:
    """
    Checks if a target URL matches any reference brand targets (e.g. contains 'paypal' inside hostname).
    Triggers dynamic asset crawling if the reference screenshot file is missing.
    """
    try:
        parsed = urlparse(target_url)
        hostname = parsed.hostname or ""
        hostname_lower = hostname.lower()
    except Exception:
        return {"candidate_brand": None, "available": False}

    # Fetch reference brands registered in database
    brands = db.query(Brand).all()
    
    matched_brand = None
    for brand in brands:
        # Simple, robust keyword heuristic (excluding exact official domain matches)
        brand_name_clean = brand.name.lower().replace(" accounts", "").replace(" login", "")
        if brand_name_clean in hostname_lower:
            # If the user is scanning the actual official domain, it's not phishing
            if hostname_lower == brand.domain.lower() or hostname_lower.endswith("." + brand.domain.lower()):
                continue
            matched_brand = brand
            break


    if not matched_brand:
        return {"candidate_brand": None, "available": False}

    # Verify reference file existence on disk
    ref_screenshot = matched_brand.reference_screenshot_path
    ref_html_path = os.path.join(REFERENCE_DIR, f"{matched_brand.name.lower()}_ref.html")

    files_exist = ref_screenshot and os.path.exists(ref_screenshot) and os.path.exists(ref_html_path)
    
    # If missing, dynamically crawl/cache it
    if not files_exist:
        success = await acquire_reference_brand_assets(matched_brand, db)
        if not success:
            return {
                "candidate_brand": matched_brand.name,
                "reference_domain": matched_brand.domain,
                "available": False,
                "reason": "Official reference brand assets could not be retrieved from domain."
            }
        
        ref_screenshot = matched_brand.reference_screenshot_path
        ref_html_path = os.path.join(REFERENCE_DIR, f"{matched_brand.name.lower()}_ref.html")

    return {
        "candidate_brand": matched_brand.name,
        "reference_domain": matched_brand.domain,
        "available": True,
        "ref_screenshot_path": ref_screenshot,
        "ref_html_path": ref_html_path
    }
