# Visual Brand Similarity & DOM Similarity Engine

This document details the architecture, math, and logical design of PhishGuard AI's **Visual Similarity** and **DOM Similarity** comparison engines.

---

## Why Visual & DOM Similarity is Critical

In modern phishing attacks, threat actors host spoof pages that imitate the look and feel of popular services (e.g. login pages of Google, Microsoft, PayPal) on unrelated or newly registered domains.
1. **URL heuristics alone are insufficient**: Sophisticated attackers buy clean-looking domains (e.g. `chase-security-portal.com` or compromised safe domains) that have no obvious structural red flags.
2. **Visual lookalike checks are decisive**: The visual and HTML structures of a credential login box remain constant. By comparing target site screenshots and HTML structures against verified reference brands, PhishGuard AI can automatically flag visual clones regardless of domain name structures.

---

## 1. Visual Similarity (SSIM + Histogram)

The visual comparison pipeline loads the captured screenshot of the target site, retrieves the official reference brand screenshot, and evaluates similarity using two complementary methods.

### A. Structural Similarity Index Measure (SSIM)
SSIM evaluates structural differences between images (luminance, contrast, and structure). Unlike simple pixel-by-pixel comparisons, SSIM matches human visual perception.
* **Math**:
  $$\text{SSIM}(x, y) = \frac{(2\mu_x\mu_y + c_1)(2\sigma_{xy} + c_2)}{(\mu_x^2 + \mu_y^2 + c_1)(\sigma_x^2 + \sigma_y^2 + c_2)}$$
  Where:
  - $\mu_x, \mu_y$ are the local means (luminance estimates) of local window patches.
  - $\sigma_x^2, \sigma_y^2$ are the local variances (contrast estimates).
  - $\sigma_{xy}$ is the local covariance (cross-correlation).
  - $c_1, c_2$ are small constants preventing zero-division errors.
* **Implementation**: We calculate SSIM using OpenCV Gaussian filters (`cv2.GaussianBlur`) over grayscale conversions of target and reference screenshots resized to $256 \times 256$ pixels.

### B. Color Histogram Correlation
SSIM operates on grayscale values and can be bypassed by identical layouts using different color palettes. To prevent this, we calculate 3-channel (BGR) color histograms (`cv2.calcHist`) and evaluate correlation (`cv2.compareHist`).
* **Output**: Bounded between `0.0` (unrelated colors) and `1.0` (identical color distributions).

---

## 2. DOM Structural Similarity

We implement a deterministic DOM similarity scorer using BeautifulSoup. We count key structural layout tags:
- forms
- inputs
- buttons
- links
- images
- iframes
- scripts
- maximum nesting depth
- credential inputs (text/password inputs)

### Zero-Inflation Filter
To prevent empty tags from artificially inflating the similarity score, we exclude elements that are zero on both DOM trees. We compute similarity using a normalized Manhattan metric over active keys:
$$\text{Score} = 1.0 - \frac{\sum_{k} |T_k - R_k|}{\sum_{k} \max(T_k, R_k)}$$
Where $T_k$ and $R_k$ are the target and reference counts for element type $k$.

---

## 3. Combined Scoring & Multi-Signal Integration

The combined similarity score integrates both signals:
$$\text{Combined Score} = (0.70 \times \text{Visual Score}) + (0.30 \times \text{DOM Score})$$

### Risk Score Integration
Visual similarity is a signal, not standalone proof. In our backend, a similarity index $\ge 60\%$ to a matched candidate brand adds **20 points** to the overall threat risk score, combining with DNS age, SSL certificate state, and Random Forest ML probabilities.

---

## Limitations & Risks
* **False Positives**: Multi-tenant portals or generic auth endpoints (e.g. Okta login boxes used by legitimate companies) may resemble official Google/Microsoft login boxes and yield high similarity scores.
* **False Negatives**: If a brand screenshot changes its official visual style or if the target site blocks screenshot rendering (anti-bot shields), similarity metrics will fall back to "Unavailable" safely.
