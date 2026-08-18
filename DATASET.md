# PhishGuard AI - Dataset Documentation

To train the machine learning baseline classifier in a reproducible and performant manner, the project utilizes a public, widely-accepted URL dataset.

## Dataset Source
* **Dataset Name**: Phishing Site URLs Dataset
* **Source URL**: Labeled subset from [73Simeon/phishing-ml](https://github.com/73Simeon/phishing-ml) containing the `phishing_site_urls.csv` registry.
* **Original Collector**: Sourced originally from Kaggle Phishing URLs records.

## Sample Distribution
To prevent class imbalance biases during baseline training, the script downloads and extracts a perfectly balanced subset of the raw data:

| URL Classification | Local Label | Subsample Size | Percentage | Original Label |
|--------------------|-------------|----------------|------------|----------------|
| Legitimate (Safe)  | `0`         | 5,000          | 50.0%      | `good`         |
| Phishing (Threat)  | `1`         | 5,000          | 50.0%      | `bad`          |
| **Total Size**     | -           | **10,000**     | **100%**   | -              |

## Preprocessing & Extraction Pipeline
1. **Streaming Download**: The training script streams the raw CSV file line-by-line via HTTP GET to avoid bloating the source control repository with massive binary files.
2. **Label Translation**:
   - Parses the label string.
   - Cleans and normalizes label tags: `"bad"` is mapped to `1` (phishing), and `"good"` is mapped to `0` (legitimate).
3. **Class Balancing Filter**: Collects the first 5,000 successfully parsed URLs of each class and terminates the stream connection immediately, saving bandwidth and system memory.
4. **Feature Extraction**:
   - Runs every collected raw URL through PhishGuard's rules engine (`app/core/heuristics/url_rules.py`).
   - Extracts 16 numeric features (lengths, character counts, Shannon entropy, protocol schemes, etc.).
   - Discards any URL that fails parsing or causes exceptions.
5. **Stratification**: Performs an 80/20 train-test split using stratified sampling (`train_test_split(..., stratify=y)`) to ensure the 50/50 target ratio is identically preserved across both training and evaluation subsets.
