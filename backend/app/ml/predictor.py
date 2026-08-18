import os
import sys
import joblib
import logging

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from app.ml.features import extract_features_for_model

logger = logging.getLogger(__name__)

MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "models"))
MODEL_JOBLIB = os.path.join(MODELS_DIR, "phishguard_rf_model.joblib")

class MLPredictor:
    def __init__(self):
        self.model = None
        self.available = False
        self.error_msg = None
        self._load_model()

    def _load_model(self):
        """
        Loads the joblib model from disk.
        Fails gracefully if the model is not found or cannot be unpickled.
        """
        if not os.path.exists(MODEL_JOBLIB):
            self.available = False
            self.error_msg = "Random Forest model binary is not trained or found."
            return
            
        try:
            self.model = joblib.load(MODEL_JOBLIB)
            self.available = True
            self.error_msg = None
        except Exception as e:
            self.model = None
            self.available = False
            self.error_msg = f"Failed to load model binary: {str(e)}"
            logger.error(self.error_msg)

    def predict_url(self, url: str) -> dict:
        """
        Extracts features from the URL and evaluates them using the loaded model.
        Returns prediction outcome and probability.
        """
        # Reload model if it was previously unavailable (handles training while server runs)
        if not self.available:
            self._load_model()
            
        if not self.available or self.model is None:
            return {
                "available": False,
                "prediction": None,
                "phishing_probability": None,
                "model": "RandomForestClassifier",
                "error": self.error_msg
            }
            
        try:
            # Extract features in ordered list
            feats = extract_features_for_model(url)
            
            # Predict
            # model.predict expects shape (n_samples, n_features)
            pred = int(self.model.predict([feats])[0])
            prob = float(self.model.predict_proba([feats])[0][1])
            
            return {
                "available": True,
                "prediction": pred,
                "phishing_probability": round(prob, 4),
                "model": "RandomForestClassifier"
            }
        except Exception as e:
            logger.error(f"Inference error for {url}: {str(e)}")
            return {
                "available": False,
                "prediction": None,
                "phishing_probability": None,
                "model": "RandomForestClassifier",
                "error": f"Prediction failed: {str(e)}"
            }

# Instantiate singleton predictor
predictor = MLPredictor()
