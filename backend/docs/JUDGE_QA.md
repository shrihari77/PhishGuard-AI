# Smart India Hackathon 2026 - Judge Q&A Guide
### Problem Statement ID: SIH1454 (PhishGuard AI)

This document provides technically precise, verified answers to questions that the judging panel may ask during evaluation, based strictly on the implemented system.

---

### 1. What problem are you solving?
We are solving the detection of phishing domains, particularly newly registered lookalike domains that imitate the layout, visual design, and user experience of legitimate, trusted brands to steal credentials.

### 2. Why phishing domains?
Phishing accounts for over 80% of reported social engineering security incidents. Phishing sites are increasingly ephemeral, spinning up and down in hours, which bypasses traditional static blacklists.

### 3. What is innovative in your approach?
Instead of relying on single-factor checks, PhishGuard AI is an **explainable multi-signal threat intelligence platform**. It integrates network analytics (DNS, RDAP, SSL), URL character features, sandboxed browser visuals (SSIM + color histograms), structural DOM mappings, and a Random Forest ML model to evaluate threat probabilities.

### 4. How does URL analysis work?
Our URL heuristics analyzer extracts structural indicators including character counts, subdomain ratios, entropy of strings, and suspicious brand keyword substrings, checking for IP-address-based routing.

### 5. How does ML work in your system?
We extract 16 distinct URL heuristics features, scale them through a normalized schema, and feed them into a pre-trained Random Forest classifier which computes a threat probability score.

### 6. Which dataset was used for training?
We trained our baseline classifier on a balanced dataset of 10,000 verifiable samples, consisting of 5,000 legitimate URLs (from Alexa top rankings) and 5,000 confirmed phishing URLs (from PhishTank public feeds).

### 7. What features are extracted for the ML model?
We extract 16 features: URL length, hostname length, counts of dots, hyphens, digits, subdomains, special characters, entropy scores of the URL/domain, and boolean flags for HTTPS, IP addresses, and brand keywords.

### 8. Why Random Forest?
Random Forest is highly resilient to overfitting, handles mix of boolean and numerical metrics, works out-of-the-box with low training overhead, and allows quick inference (under 1 millisecond), matching our fast-detection hackathon criteria.

### 9. How do you detect newly registered domains?
We query the registration dates dynamically via async RDAP/WHOIS protocols and calculate the age of the domain in days. Domains registered under 30 days are assigned elevated risk values.

### 10. How does RDAP work?
RDAP (Registration Data Access Protocol) is the modern, structured JSON-based replacement for traditional plaintext WHOIS queries, permitting automated, safe parsing of domain age and registrar data.

### 11. Why DNS analysis?
Phishing domains often lack complete mail exchange (MX) or namespace configuration records. We query resolved A, AAAA, MX, NS, and TXT records to confirm domain operational integrity.

### 12. Why SSL analysis?
Many phishing campaigns use free SSL certificates (e.g. Let's Encrypt) with short validity periods, or lack valid chains. We establish an SSL handshake to verify the expiry timelines, CN values, and certificate trust chains.

### 13. Why Playwright?
Playwright runs a headless Chromium browser in an isolated sandbox. This allows us to load the target website safely, extract dynamic DOM elements, verify redirect routes, and capture full visual screenshots without exposing the server host.

### 14. Why visual similarity?
Phishing pages are visually identical to the target brand login screen, even if their domains are completely different. Comparing screenshots exposes lookalike spoof pages immediately.

### 15. How does SSIM work in your engine?
We resize target and reference screenshots to $256 \times 256$ pixels, convert them to grayscale, and compute the Structural Similarity Index (SSIM) over local Gaussian windows. This represents structural matches (luminance, contrast) rather than raw pixel diffs. We combine it with BGR color channel histogram correlation (70% SSIM, 30% Histogram).

### 16. How does DOM similarity work?
We extract HTML tag features (forms, inputs, scripts, links) and maximum nesting depth. We filter out zero-inflation (tags missing on both pages) and evaluate similarity using a normalized Manhattan metric.

### 17. How do you identify the brand?
Our candidate brand matcher checks target hostnames for brand keyword substrings (e.g. `paypal`, `google`). If a match is found, it retrieves the official brand assets from the database and runs comparisons.

### 18. How do you prevent SSRF (Server-Side Request Forgery)?
Before resolving any URL, we validate it using strict network blocks. We block localhost, `127.0.0.1`, private IP address ranges (RFC 1918: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), local link-local ranges, cloud metadata IPs (`169.254.169.254`), and unsupported protocols (only HTTP/HTTPS are allowed).

### 19. How do you safely scan malicious websites?
We disable file downloads in Playwright, limit redirects to a maximum of 3, enforce a strict 10-second browser load timeout, sandboxed browser execution, and run post-redirect validation checks to prevent redirects to internal addresses.

### 20. What happens if one signal fails?
We implement strict try-except fault-tolerant blocks. If WHOIS or DNS queries fail or time out, we mark those signals as "unavailable" and continue computing risk scores using the remaining active layers.

### 21. How is your solution scalable?
The engine uses asynchronous API routers, dynamic on-demand brand asset caching, and SQLite. In production, it easily scales to PostgreSQL and Redis-based background queues.

### 22. What are the limitations?
Visual similarity requires pre-seeded brand references. If a brand is not in the catalog, visual matching is bypassed, though URL heuristics, SSL, and ML predictions remain fully active.

### 23. What is the false-positive problem?
Official enterprise single sign-on (SSO) portals (e.g., Okta screens used by private companies) might look identical to Microsoft/Google login screens, yielding high visual scores. We mitigate this by checking if the domain is a known safe partner or subdomain.

### 24. What is the future scope?
We plan to integrate visual object detection (YOLO) to identify logo positions, implement deep learning visual embeddings, and package the detection engine into browser extensions and DNS resolvers.

### 25. How is this different from a simple blacklist?
Blacklists are reactive and fail against zero-day phishing links. PhishGuard AI is proactive, evaluating live visual layouts and ML features to block brand clones in real time.
