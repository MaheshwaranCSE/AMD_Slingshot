import joblib
import pandas as pd
import os

class IntegrityModel:
    def __init__(self, model_path="model.joblib"):
        self.model_path = model_path
        self.model = None
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            print(f"Warning: {self.model_path} not found. Returning naive scores.")
            self.model = None

    def predict_risk(self, data: dict) -> float:
        """
        Take behavioral metrics and return a risk score (0-100).
        0 = Normal, 100 = Highly anomalous
        """
        if not self.model:
            # Fallback naive logic if model is missing
            score = (
                data.get("tabSwitches", 0) * 5 + 
                data.get("copyPasteEvents", 0) * 10 + 
                data.get("windowBlurs", 0) * 5 +
                data.get("overlaysDetected", 0) * 50
            )
            return min(score, 100.0)

        # Prepare for model
        features = ['tabSwitches', 'copyPasteEvents', 'windowBlurs', 'overlaysDetected']
        
        # Create a single row DataFrame
        df = pd.DataFrame([data])
        # Ensure only the necessary features are present, fill missing with 0
        for f in features:
            if f not in df.columns:
                df[f] = 0
                
        X = df[features]
        
        # Isolation Forest prediction: 1 = Inlier (normal), -1 = Outlier (anomaly)
        prediction = self.model.predict(X)[0]
        
        # Decision function: lower values mean more anomalous
        score = self.model.decision_function(X)[0]
        
        # Convert decision function score to a 0-100 risk percentage
        # Decision function is roughly between -0.5 (very anomalous) and 0.5 (normal)
        # We will map: 0.2 -> 0%, -0.2 -> 100%
        # It's an approximation.
        risk = 50 - (score * 250)
        
        # Cap between 0 and 100
        risk = max(0.0, min(100.0, risk))
        
        # Add penalty if overlay detected just to be sure
        if data.get("overlaysDetected", 0) > 0:
            risk = max(risk, 80.0)

        return risk

# Singleton instance
integrity_model = IntegrityModel()
