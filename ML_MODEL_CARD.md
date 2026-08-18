# Machine Learning Model Card - PhishGuard AI Baseline Classifier

## Model Details
* **Model Name**: PhishGuard Random Forest Baseline Classifier
* **Model Version**: `v0.1.0`
* **Model Type**: Ensemble Classifier (Random Forest)
* **Training Date**: August 16, 2026
* **Developer**: PhishGuard AI Core Team

## Intended Use
* **Primary Purpose**: Evaluates structural, pattern, and entropy indicators of a submitted URL to produce a phishing probability score.
* **Scope**: Acts as one of the key signals in the PhishGuard multi-signal engine. It does **not** make the final standalone decision, but provides classification evidence.
* **Out of Scope**: Should not be used to block domains without verifying other signals (WHOIS age, SSL validity, visual checks).

## Features Schema
The model uses 16 numeric features extracted directly from URL strings:

1. `url_length`: Total length of the URL.
2. `hostname_length`: Length of the hostname.
3. `path_length`: Length of the path string.
4. `query_length`: Length of query parameters.
5. `dot_count`: Number of dots.
6. `hyphen_count`: Number of hyphens.
7. `digit_count`: Number of numeric digits.
8. `special_character_count`: Count of non-alphanumeric characters.
9. `subdomain_count`: Number of subdomains.
10. `is_ip_address`: Direct IP usage (1 or 0).
11. `is_https`: Secure protocol usage (1 or 0).
12. `suspicious_keywords`: Count of phishing terms (1 or 0).
13. `url_entropy`: Shannon entropy score of URL.
14. `domain_entropy`: Shannon entropy score of registered domain.
15. `presence_of_at`: Presence of `@` symbol (1 or 0).
16. `presence_of_double_slash`: Redirect double slashes in path (1 or 0).

## Evaluation Methodology
* **Split**: Stratified 80/20 train/test split (7,999 train, 2,000 evaluation samples).
* **Hyperparameters**: `n_estimators=100`, `random_state=42`, `class_weight="balanced"`.

## Evaluation Results
The following metrics were evaluated during model training:

| Metric | Score |
|--------|-------|
| **Accuracy** | 0.8655 |
| **Precision** | 0.8788 |
| **Recall** (Sensitivity) | 0.8480 |
| **F1-Score** | 0.8631 |
| **ROC-AUC** | 0.9357 |

### Confusion Matrix
* **True Negatives (TN)**: 883 (Legitimate classified as Legitimate)
* **False Positives (FP)**: 117 (Legitimate classified as Phishing)
* **False Negatives (FN)**: 152 (Phishing classified as Legitimate)
* **True Positives (TP)**: 848 (Phishing classified as Phishing)

## Limitations & Risks
* **Structural Evasion**: Adversaries can easily bypass the model by buying short, clean-looking domains (e.g. `chase-secure.com` -> short hostname, low entropy) or compromising legitimate, established sites.
* **No Live Context**: The model evaluates static URL strings and does not analyze WHOIS, DNS records, or visual layout changes.
* **Mitigation**: This model is never used in isolation. The API incorporates visual checks (Playwright) and registration details to ensure lookalike phishing pages are successfully flagged even if their URL matches legitimate structures.
