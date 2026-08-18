# Smart India Hackathon 2026 - Demo Guide
### Problem Statement ID: SIH1454 (PhishGuard AI)

This guide provides a structured 5-7 minute demonstration script that walks judges through the PhishGuard AI interface, highlighting its security controls and detection engines.

---

## Demonstration Timeline & Script

### Phase 1: Problem & Architecture (0:00 - 1:00)
* **Action**: Display the React Dashboard. Explain the threat landscape.
* **Script**: 
  > "Good day, judges. We are presenting PhishGuard AI, an intelligent explainable platform to detect phishing domains. Traditional static blacklists fail to catch zero-day phishing lookalike domains because attackers spin domains up and down in hours. 
  > Our solution evaluates threats across multiple layers: URL heuristics, network DNS, registrar WHOIS age, SSL certificate validity, sandboxed browser DOM tag vectors, OpenCV-based grayscaled SSIM and color histogram similarity, and a Random Forest ML model."

### Phase 2: Live Scanning - Safe Site (1:00 - 2:00)
* **Action**: Enter `https://example.com` in the input bar and click "Scan URL".
* **Script**:
  > "Let's run a scan on a safe, public domain: `https://example.com`. 
  > Watch the progressive log terminal on the dashboard. It prints the active execution stages: URL validation, SSRF checks, DNS/RDAP lookup, SSL handshake, Playwright sandboxed browser rendering, and ML inference. 
  > The scan resolves. As you can see, the threat gauge outputs LOW RISK. The SSL is valid, the registrar age is 9700+ days, and the ML model assigns a low probability. Visual similarity is correctly marked as unavailable because no brand candidate keyword was triggered."

### Phase 3: Visual & DOM Spoof Scan - Demo Target (2:00 - 4:00)
* **Action**: Click the "PayPal Spoof" button in the "SIH Offline Demo Targets" selector.
* **Script**:
  > "To demonstrate a phishing target safely without requesting malicious URLs, we have built a local mock sandbox. Clicking 'PayPal Spoof' scans a mock login portal.
  > Let's analyze the results. The calibrated risk engine marks this as HIGH RISK. 
  > Under visual comparison, we see a side-by-side display: the official reference PayPal page on the left, and the scanned target page on the right. 
  > The system shows a Combined Similarity of 83%. The grayscaled SSIM score is 85%, and the color histogram similarity is 82%. 
  > Look at the DOM analyzer details: the tag counts for forms, inputs, and depths are almost identical. Crucially, the scanner flags: 'Credential login form submits to an external domain' because the form action targets an external, attacker-controlled domain."

### Phase 4: Machine Learning & Security Hardening (4:00 - 5:00)
* **Action**: Scroll to the Random Forest prediction card.
* **Script**:
  > "Our Random Forest URL classifier extracts 16 features from the link structures and assigns a 73% phishing probability, contributing to the threat verdict. 
  > Let's verify our security hardening by entering a local loopback IP: `http://127.0.0.1/` and clicking scan. 
  > The scanner immediately blocks the request with a warning: 'SSRF safety check triggered'. It prevents attackers from using our sandbox to probe internal localhost ports or cloud metadata endpoints."

### Phase 5: History & PDF Reports (5:00 - 6:00)
* **Action**: Click on the History tab, then click on the latest scan report and click "PDF Report".
* **Script**:
  > "All scans are committed in a transaction-safe SQLite database. We can review past scans in the History log.
  > Clicking the PDF Report button compiles a clean cybersecurity report on-the-fly containing all threat vectors, breakdowns, and warnings. This report is ready to download for security audits."

### Phase 6: Conclusion & Impact (6:00 - 7:00)
* **Script**:
  > "PhishGuard AI provides a realistic, modular, and explainable phishing detection solution, balancing network metrics and machine learning to secure the web. Thank you. We are open to your questions."
