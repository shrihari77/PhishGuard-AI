# PhishGuard AI
### Smart India Hackathon 2026 - Problem Statement ID: SIH1454

PhishGuard AI is an intelligent, explainable, multi-signal phishing-domain detection platform. It evaluates suspicious URLs to detect visual and structural lookalikes targeting high-profile brands.

---

## 1. Problem Understanding (SIH1454)
Phishing sites account for the majority of credential theft incidents globally. Attackers routinely purchase newly registered domains, style them to clone legitimate portals (like PayPal or Google), and deploy them in hours. Traditional static blacklists fail to detect these zero-day links because of their short lifespans. PhishGuard AI solves this by dynamically evaluating the visual similarity, HTML structures, and heuristic signals of target sites in real-time.

---

## 2. Proposed Solution
PhishGuard AI analyzes threat vectors across several layers:
1. **URL heuristics**: Checks string counts, character anomalies, entropy, and brand keywords.
2. **Network indicators**: Dynamic async DNS resolutions, registry ages (RDAP/WHOIS), and SSL certificate chains.
3. **Playwright Sandbox**: Safe browser rendering, redirect control, download blocks, and screenshot capture.
4. **DOM layout matching**: HTML tag counts, depths, and external credential submissions.
5. **Visual Comparison**: Structural Similarity Index (SSIM) and color histogram comparisons against trusted reference brands.
6. **Machine Learning Predictor**: A pre-trained Random Forest model evaluating URL features.

---

## 3. System Architecture Diagram

```mermaid
graph TD
    User([User Client]) -->|Scan Requests| React[React Dashboard]
    React -->|REST Calls| FastAPI[FastAPI Backend]
    FastAPI -->|SSRF Check| Security[Security Validation Layer]
    Security -->|Parse URL| Analysis[Multi-Signal Analysis Engine]
    
    subgraph Analysis [Analysis Engine Layers]
        URL[URL Heuristic Extractor]
        DNS[DNS & RDAP Resolver]
        SSL[SSL Handshake Inspector]
        Playwright[Playwright Browser Sandbox]
        DOM[BeautifulSoup HTML DOM Parser]
        Matcher[Brand Candidate Matcher]
        SSIM[SSIM Visual Comparator]
        RF[Random Forest ML Model]
    end
    
    Analysis -->|Compile Scores| Risk[Calibrated Risk Scorer]
    Risk -->|Commit Details| DB[(SQLite DB)]
    DB -->|Render Metrics| React
    Risk -->|Generate Report| Reports[JSON/CSV/PDF Reports]
```

---

## 4. Scan Sequence Diagram

```mermaid
sequence_plan
```

Wait, in Markdown, we write standard Mermaid sequence diagrams:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Frontend as React Dashboard
    participant API as FastAPI Router
    participant Security as SSRF Security Layer
    participant Analyzer as Core Analyzer
    participant Playwright as Playwright Browser
    participant Sim as Similarity Engine
    participant ML as Random Forest Model
    participant DB as SQLite Database

    User->>Frontend: Input URL / Trigger Demo
    Frontend->>API: POST /api/v1/analyze/url (or demo/analyze)
    API->>Security: Validate Host (SSRF Loopback Block)
    alt Safe URL
        Security-->>API: Safe (True)
    else Unsafe URL
        Security-->>API: Rejected (HTTP 400)
    end
    API->>Analyzer: Initiate Pipeline
    Analyzer->>Playwright: Launch Sandboxed Chromium
    Playwright->>Playwright: Capture Screenshot & DOM HTML
    Analyzer->>Sim: Run SSIM & DOM Layout Comparison
    Analyzer->>ML: Run Classifier Inference (16 features)
    Analyzer->>API: Compile Risk Scores (0-100) & Warnings
    API->>DB: Save Scan & Detail records
    API-->>Frontend: Return Scan Details JSON
    Frontend-->>User: Display Threat Gauge & Screenshot Dials
```

---

## 5. Technology Stack
* **Backend**: FastAPI (Python 3.11+), Uvicorn ASGI Server
* **Database**: SQLite with SQLAlchemy ORM (configured for PostgreSQL migration)
* **Web Scraping / Sandbox**: Playwright (Headless Chromium), BeautifulSoup4
* **Image Processing**: OpenCV Headless, Pillow, NumPy
* **Machine Learning**: Scikit-Learn, Pandas, Joblib
* **PDF Reports**: fpdf2
* **Frontend**: React, Vite, Tailwind CSS, Axios, Lucide React

---

## 6. Module Explanations

### A. Machine Learning Pipeline (Random Forest)
We extract 16 distinct URL heuristics (length, dot counts, subdomains, digit ratios, Shannon entropy) and pass them through a normalized vector scale. A pre-trained `RandomForestClassifier` (trained on a balanced set of 10,000 Alexa and PhishTank URLs) computes a threat probability.

### B. Visual Similarity (SSIM & Histogram)
Screenshots are resized to $256 \times 256$ pixels.
* **SSIM (Structural Similarity)**: Evaluates local grayscaled luminance, contrast, and structure cross-correlation.
* **Color Histogram**: Evaluates 3-channel (BGR) color correlations.
* **Combined Visual Score**: $0.70 \times \text{SSIM} + 0.30 \times \text{Histogram}$.

### C. DOM Structural Similarity
BeautifulSoup extracts element arrays. It filters out elements missing from both DOM trees (zero-inflation filter) and evaluates similarity using a normalized Manhattan metric over active keys.

### D. Calibrated Risk Scorer
Aggregates the multi-signal weights:
* ML probability: Max 30%
* Visual Similarity: Max 20%
* DOM Similarity: Max 15%
* SSL Handshake: Max 15%
* Domain Age (WHOIS): Max 10%
* Heuristic features / IP: Max 10%
* **Verdicts**: `LOW RISK` (0-34), `MEDIUM RISK` (35-69), `HIGH RISK` (70-100).

---

## 7. Security Hardening & SSRF Protection
* **SSRF Blocks**: Resolves hostnames and rejects private subnets (RFC 1918), loopback (`127.0.0.1`), link-local networks, and cloud metadata endpoints (`169.254.169.254`).
* **Sandbox Enforcement**: Disables browser file downloads, limits redirects to a maximum of 3, restricts navigation to HTTP/HTTPS, and enforces a strict 10-second browser load timeout.

---

## 8. Installation & Setup

### Virtual Environment Setup
```bash
# Clone and navigate
cd PhishGuard-AI

# Create virtual env
python -m venv venv

# Activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (cmd):
.\venv\Scripts\activate.bat
```

### Install Requirements
```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r backend/requirements.txt

# Install Playwright browser binaries
playwright install chromium
```

---

## 9. Running the Application

### Start Backend API Server
```bash
# Start server from root
python backend/run.py
```
API runs at: `http://127.0.0.1:8000/`

### Start React Frontend
```bash
# Navigate and start dev server
cd frontend
npm install
npm run dev
```
Dashboard runs at: `http://localhost:5173/`

---

## 10. Demonstration Guide (Safe Test Workflow)
Judges can evaluate the system using the **SIH Offline Demo Targets** selector on the dashboard:
1. **PayPal Official**: Simulates standard brand references, registering low visual threat.
2. **PayPal Spoof**: Clones PayPal's styling but submits credentials externally. Flags high SSIM, mismatched DOM, and results in a `HIGH RISK` verdict.
3. **Unrelated Site**: Loads a tech blog, showing low visual and DOM similarity.
4. **SSRF validation**: Inputting `http://127.0.0.1/` immediately triggers loopback blocks.
5. **PDF Reports**: Generate on-the-fly PDF threat reports containing risk breakdown metrics.
