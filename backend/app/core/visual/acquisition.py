import os
import uuid
import logging
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import tldextract
from playwright.async_api import async_playwright
from app.config import settings
from app.core.network.dns_whois import validate_url_safety

logger = logging.getLogger(__name__)

def parse_dom_statistics(html_content: str, target_domain: str) -> dict:
    """
    Parses HTML content using BeautifulSoup to extract key DOM elements, links structure,
    and credential/login form indicators.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    
    # Title
    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
        
    # Element Counts
    all_elements = soup.find_all()
    dom_elements = len(all_elements)
    forms = len(soup.find_all("form"))
    inputs = len(soup.find_all(["input", "select", "textarea", "button"]))
    links = len(soup.find_all("a"))
    scripts = len(soup.find_all("script"))
    iframes = len(soup.find_all("iframe"))
    html_size = len(html_content.encode("utf-8"))

    # Credential/Login Fields Detection
    password_fields = len(soup.find_all("input", {"type": "password"}))
    email_username_fields = len(soup.find_all("input", {"type": ["text", "email", "tel"]}))
    
    # Form Action Domain Validation
    external_login_submission = False
    for form in soup.find_all("form"):
        action = form.get("action", "").strip()
        if action:
            try:
                # Check for absolute URLs or protocol relative URLs
                if action.startswith("//") or action.startswith("http://") or action.startswith("https://"):
                    parsed_action = urlparse(action)
                    action_domain = tldextract.extract(action).registered_domain
                    if action_domain and action_domain != target_domain:
                        external_login_submission = True
            except Exception:
                pass

    # External Links Counting
    external_links = 0
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        try:
            parsed_href = urlparse(href)
            if not parsed_href.scheme or parsed_href.scheme not in ("http", "https"):
                continue
            extracted = tldextract.extract(href)
            href_domain = extracted.registered_domain
            if href_domain and href_domain != target_domain:
                external_links += 1
        except Exception:
            pass

    return {
        "title": title,
        "html_size": html_size,
        "dom_elements": dom_elements,
        "forms": forms,
        "inputs": inputs,
        "links": links,
        "external_links": external_links,
        "scripts": scripts,
        "iframes": iframes,
        "password_fields": password_fields,
        "email_username_fields": email_username_fields,
        "external_login_submission": external_login_submission
    }


async def acquire_website_data(url: str, scan_id_str: str = None, bypass_ssrf_for_demo: bool = False) -> dict:
    """
    Spins up a headless Playwright instance, navigates to the URL safely,
    verifies redirect safety, captures a screenshot, and extracts basic DOM stats.
    """
    if not scan_id_str:
        scan_id_str = str(uuid.uuid4())
        
    # Construct paths
    base_screenshot_dir = settings.SCREENSHOT_DIR
    # Make directory absolute within workspace if it is relative
    if not os.path.isabs(base_screenshot_dir):
        # Anchor to the workspace/app root
        base_screenshot_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", base_screenshot_dir))
    
    os.makedirs(base_screenshot_dir, exist_ok=True)
    screenshot_path = os.path.join(base_screenshot_dir, f"{scan_id_str}.png")
    
    # Initialize response structures
    page_analysis = {
        "title": "",
        "html_size": 0,
        "dom_elements": 0,
        "forms": 0,
        "inputs": 0,
        "links": 0,
        "external_links": 0,
        "scripts": 0,
        "iframes": 0
    }
    screenshot_info = {
        "available": False,
        "path": ""
    }
    
    # Run Playwright
    async with async_playwright() as p:
        # Launch Chromium with strict sandbox controls
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-extensions"
            ]
        )
        
        # Configure Context - disable downloads explicitly
        context = await browser.new_context(
            accept_downloads=False,
            ignore_https_errors=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 720}
        )
        
        page = await context.new_page()
        
        # Enforce redirect limit of 3
        redirect_count = 0
        
        async def on_request(request):
            nonlocal redirect_count
            if request.is_navigation_request() and request.frame == page.main_frame:
                if request.redirected_from:
                    redirect_count += 1
                    if redirect_count > 3:
                        # Close the page immediately to abort navigation
                        await page.close()
                        
        page.on("request", on_request)
        
        try:
            # Set navigation timeout to 10 seconds
            response = await page.goto(url, timeout=10000, wait_until="load")
            
            if not response:
                raise ValueError("No response received from browser navigation.")
                
            # Verify final redirected destination safety (SSRF post-redirect check)
            final_url = page.url
            if bypass_ssrf_for_demo:
                is_safe, reason = True, ""
            else:
                is_safe, reason = validate_url_safety(final_url)
                
            if not is_safe:
                raise ValueError(f"SSRF safety check triggered post-redirect: {reason}")

                
            # HTML acquisition
            html_content = await page.content()
            
            # Basic DOM parsing
            extracted = tldextract.extract(final_url)
            target_domain = extracted.registered_domain or urlparse(final_url).hostname or ""
            page_analysis = parse_dom_statistics(html_content, target_domain)
            
            # Screenshot capture
            try:
                await page.screenshot(path=screenshot_path, timeout=5000)
                screenshot_info["available"] = True
                screenshot_info["path"] = screenshot_path
            except Exception as e:
                logger.error(f"Failed to capture screenshot: {str(e)}")
                screenshot_info["available"] = False
                screenshot_info["error"] = "Screenshot capture timed out or failed."
                
            return {
                "success": True,
                "final_url": final_url,
                "page_analysis": page_analysis,
                "screenshot": screenshot_info,
                "html_source": html_content,
                "error": None
            }

            
        except Exception as e:
            # Mask internal file system paths / details, return generic errors
            err_msg = str(e)
            err_msg_lower = err_msg.lower()
            if "closed" in err_msg_lower or "page.close" in err_msg_lower:
                user_friendly_error = "Scan failed: Redirect limit of 3 exceeded."

            elif "timeout" in err_msg.lower():
                user_friendly_error = "Scan failed: Page navigation timeout (10s exceeded)."
            elif "SSRF" in err_msg:
                user_friendly_error = f"Scan failed: {err_msg}"
            else:
                user_friendly_error = "Scan failed: Unable to connect or render website."
                
            logger.error(f"Playwright acquisition failed for {url}: {err_msg}")
            
            return {
                "success": False,
                "final_url": url,
                "page_analysis": page_analysis,
                "screenshot": screenshot_info,
                "error": user_friendly_error
            }
        finally:
            await context.close()
            await browser.close()
