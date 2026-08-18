import os
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import pytest
from unittest.mock import patch
from app.core.visual.acquisition import acquire_website_data

class MockHTMLHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress logging request details to stderr to keep test output clean
        return

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"""
            <html>
                <head><title>PhishGuard Test Page</title></head>
                <body>
                    <h1>Welcome to the Test</h1>
                    <form action="/submit" method="POST">
                        <input type="text" name="username" />
                        <input type="password" name="password" />
                        <button type="submit">Submit</button>
                    </form>
                    <a href="https://example.com/external-resource">External Link</a>
                    <a href="/internal-path">Internal Link</a>
                    <script>console.log('PhishGuard Test Script');</script>
                    <iframe></iframe>
                </body>
            </html>
            """)
        elif self.path == "/redirect1":
            self.send_response(302)
            self.send_header("Location", "/redirect2")
            self.end_headers()
        elif self.path == "/redirect2":
            self.send_response(302)
            self.send_header("Location", "/redirect3")
            self.end_headers()
        elif self.path == "/redirect3":
            self.send_response(302)
            self.send_header("Location", "/redirect4")
            self.end_headers()
        elif self.path == "/redirect4":
            self.send_response(302)
            self.send_header("Location", "/redirect5")
            self.end_headers()
        elif self.path == "/redirect5":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"Redirect limit landing page")

        elif self.path == "/download":
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", "attachment; filename=test.exe")
            self.end_headers()
            self.wfile.write(b"Unsafe Binary Execution Download Payload")
        elif self.path == "/slow":
            # Sleep 12 seconds to trigger our 10-second timeout limit
            time.sleep(12)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Slow Page content")
        else:
            self.send_response(404)
            self.end_headers()

@pytest.fixture(scope="module")
def local_test_server():
    """
    Spins up a lightweight Python HTTP server on a random open port.
    Runs in a daemon thread so it terminates when the test run ends.
    """
    server = HTTPServer(("127.0.0.1", 0), MockHTMLHandler)

    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
    yield f"http://127.0.0.1:{port}"
    server.shutdown()
    server.server_close()

@pytest.mark.asyncio
async def test_successful_page_rendering(local_test_server):
    # Patch the SSRF check to allow connecting to local test server IP (127.0.0.1)
    with patch("app.core.visual.acquisition.validate_url_safety", return_value=(True, "")):
        result = await acquire_website_data(local_test_server, scan_id_str="test-success-scan")
        
        assert result["success"] is True
        assert "test-success-scan" in result["screenshot"]["path"]
        
        # Verify DOM parsing stats
        stats = result["page_analysis"]
        assert stats["title"] == "PhishGuard Test Page"
        assert stats["forms"] == 1
        assert stats["inputs"] == 3 # username, password, button
        assert stats["links"] == 2
        assert stats["external_links"] == 1
        assert stats["scripts"] == 1
        assert stats["iframes"] == 1
        assert stats["html_size"] > 0
        
        # Clean up captured screenshot
        if os.path.exists(result["screenshot"]["path"]):
            os.remove(result["screenshot"]["path"])

@pytest.mark.asyncio
async def test_page_navigation_timeout(local_test_server):
    with patch("app.core.visual.acquisition.validate_url_safety", return_value=(True, "")):
        # Call slow page
        result = await acquire_website_data(f"{local_test_server}/slow", scan_id_str="test-timeout-scan")
        
        assert result["success"] is False
        assert "timeout" in result["error"].lower()

@pytest.mark.asyncio
async def test_redirect_limit_exceeded(local_test_server):
    with patch("app.core.visual.acquisition.validate_url_safety", return_value=(True, "")):
        # Trigger redirects: /redirect1 -> /redirect2 -> /redirect3 -> /redirect4 (4 redirects)
        result = await acquire_website_data(f"{local_test_server}/redirect1", scan_id_str="test-redirect-scan")
        
        assert result["success"] is False
        assert "Redirect limit of 3 exceeded" in result["error"]

@pytest.mark.asyncio
async def test_download_blocking(local_test_server):
    with patch("app.core.visual.acquisition.validate_url_safety", return_value=(True, "")):
        result = await acquire_website_data(f"{local_test_server}/download", scan_id_str="test-download-scan")
        
        # Since accept_downloads=False is configured, Playwright either navigates to the page source 
        # (treating it as raw text) or raises a download event. It should not save any file to host filesystem.
        # Verify that no test.exe exists in our workspace
        assert not os.path.exists("test.exe")
        
        # Clean up screenshots if created
        if result["screenshot"]["available"] and os.path.exists(result["screenshot"]["path"]):
            os.remove(result["screenshot"]["path"])

@pytest.mark.asyncio
async def test_ssrf_rejection_in_acquisition(local_test_server):
    # Do NOT patch validate_url_safety - loopback request should be rejected immediately
    result = await acquire_website_data(f"{local_test_server}/", scan_id_str="test-ssrf-scan")
    
    assert result["success"] is False
    assert "SSRF" in result["error"]
