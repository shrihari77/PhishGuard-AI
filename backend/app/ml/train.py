import os
import sys
import json
import httpx
from datetime import datetime, timezone
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
import joblib

# Set path context for module loading
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from app.ml.features import FEATURE_NAMES, extract_features_for_model

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "data"))
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "models"))

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

DATASET_CSV = os.path.join(DATA_DIR, "balanced_subset.csv")
MODEL_JOBLIB = os.path.join(MODELS_DIR, "phishguard_rf_model.joblib")
FEATURE_JSON = os.path.join(MODELS_DIR, "feature_schema.json")
METADATA_JSON = os.path.join(MODELS_DIR, "model_metadata.json")

def download_and_extract_balanced_dataset(limit_per_class: int = 5000):
    """
    Asynchronously streams the raw CSV dataset from GitHub, collects a balanced
    subset of raw URLs (phishing vs. legitimate), and saves it to a local CSV.
    """
    url = "https://raw.githubusercontent.com/73Simeon/phishing-ml/master/phishing_site_urls.csv"
    bads = []
    goods = []
    
    print("[ML TRAIN] Streaming raw dataset to extract a balanced subset...")
    
    # We use a synchronous request client here since training runs as a CLI command
    with httpx.stream("GET", url, timeout=30.0) as r:
        lines_count = 0
        for line in r.iter_lines():
            lines_count += 1
            if "," not in line:
                continue
            try:
                # Split from right to handle commas inside URLs
                parts = line.rsplit(",", 1)
                u = parts[0].strip()
                label = parts[1].strip().lower()
                
                # bad represents phishing, good represents legitimate
                if label == "bad" and len(bads) < limit_per_class:
                    bads.append((u, 1))
                elif label == "good" and len(goods) < limit_per_class:
                    goods.append((u, 0))
                    
                if len(bads) >= limit_per_class and len(goods) >= limit_per_class:
                    break
            except Exception:
                pass
                
    print(f"[ML TRAIN] Stream parsed {lines_count} lines. Collected Bads: {len(bads)}, Goods: {len(goods)}")
    
    # Save to local CSV
    all_samples = bads + goods
    df = pd.DataFrame(all_samples, columns=["url", "label"])
    df.to_csv(DATASET_CSV, index=False)
    print(f"[ML TRAIN] Balanced dataset saved to {DATASET_CSV}")

def train_baseline_model():
    """
    Loads the balanced raw URL dataset, runs feature extraction, trains
    the RandomForestClassifier, evaluates performance, and saves model artifacts.
    """
    if not os.path.exists(DATASET_CSV):
        download_and_extract_balanced_dataset()
        
    df = pd.read_csv(DATASET_CSV)
    print(f"[ML TRAIN] Loaded balanced dataset. Size: {len(df)} rows.")
    
    X_list = []
    y_list = []
    
    print("[ML TRAIN] Starting feature extraction for training dataset. This may take a few seconds...")
    success_count = 0
    
    for idx, row in df.iterrows():
        url = row["url"]
        label = int(row["label"])
        try:
            feats = extract_features_for_model(url)
            X_list.append(feats)
            y_list.append(label)
            success_count += 1
        except Exception as e:
            # Skip invalid URLs
            pass
            
    print(f"[ML TRAIN] Successfully extracted features for {success_count}/{len(df)} URLs.")
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    # Stratified split to preserve class ratios
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"[ML TRAIN] Train size: {X_train.shape[0]}, Test size: {X_test.shape[0]}")
    
    # Initialize Random Forest classifier
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    )
    
    print("[ML TRAIN] Fitting RandomForestClassifier...")
    model.fit(X_train, y_train)
    
    # Evaluations
    y_pred = model.predict(X_test)
    y_probs = model.predict_proba(X_test)[:, 1]
    
    accuracy = float(accuracy_score(y_test, y_pred))
    precision = float(precision_score(y_test, y_pred))
    recall = float(recall_score(y_test, y_pred))
    f1 = float(f1_score(y_test, y_pred))
    auc = float(roc_auc_score(y_test, y_probs))
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    print("\n" + "="*40)
    print("      EVALUATION METRICS SUMMARY")
    print("="*40)
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print(f"ROC-AUC:   {auc:.4f}")
    print(f"Confusion Matrix: \n  TN: {cm[0][0]}, FP: {cm[0][1]}\n  FN: {cm[1][0]}, TP: {cm[1][1]}")
    print("="*40 + "\n")
    
    # Serialize artifacts
    print(f"[ML TRAIN] Saving model binary to {MODEL_JOBLIB}...")
    joblib.dump(model, MODEL_JOBLIB)
    
    print(f"[ML TRAIN] Saving feature schema to {FEATURE_JSON}...")
    with open(FEATURE_JSON, "w") as fj:
        json.dump({"features": FEATURE_NAMES}, fj, indent=4)
        
    print(f"[ML TRAIN] Saving metadata file to {METADATA_JSON}...")
    metadata = {
        "model_name": "RandomForestClassifier",
        "training_date": datetime.now(timezone.utc).isoformat(),
        "dataset_source": "https://github.com/73Simeon/phishing-ml (phishing_site_urls.csv balanced subset)",
        "number_of_samples": success_count,
        "feature_count": len(FEATURE_NAMES),
        "feature_names": FEATURE_NAMES,
        "evaluation_metrics": {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "roc_auc": auc,
            "confusion_matrix": cm
        }
    }
    with open(METADATA_JSON, "w") as fm:
        json.dump(metadata, fm, indent=4)
        
    print("[ML TRAIN] Training pipeline execution completed successfully!")

if __name__ == "__main__":
    train_baseline_model()
