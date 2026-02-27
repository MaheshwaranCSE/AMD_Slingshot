import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

def generate_synthetic_data(n_samples=1000):
    """
    Generate synthetic behavioral data for training.
    Normal behavior: few tab switches, copy-pastes, window blurs, 0 overlays.
    Anomalous behavior: many of the above.
    """
    np.random.seed(42)
    
    # Normal data (90%)
    n_normal = int(n_samples * 0.9)
    normal_data = pd.DataFrame({
        'tabSwitches': np.random.poisson(lam=1, size=n_normal),
        'copyPasteEvents': np.random.poisson(lam=0.5, size=n_normal),
        'windowBlurs': np.random.poisson(lam=0.5, size=n_normal),
        'overlaysDetected': np.zeros(n_normal, dtype=int)
    })
    
    # Anomalous data (10%)
    n_anomalous = n_samples - n_normal
    anomalous_data = pd.DataFrame({
        'tabSwitches': np.random.poisson(lam=10, size=n_anomalous),
        'copyPasteEvents': np.random.poisson(lam=8, size=n_anomalous),
        'windowBlurs': np.random.poisson(lam=5, size=n_anomalous),
        'overlaysDetected': np.random.binomial(n=1, p=0.8, size=n_anomalous) # High chance of overlay
    })
    
    # Combine
    data = pd.concat([normal_data, anomalous_data], ignore_index=True)
    return data

def train_model():
    print("Generating synthetic data...")
    df = generate_synthetic_data()
    
    features = ['tabSwitches', 'copyPasteEvents', 'windowBlurs', 'overlaysDetected']
    X = df[features]
    
    print("Training Isolation Forest model...")
    # contamination=0.1 because we generated 10% anomalous data
    model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
    model.fit(X)
    
    print("Saving model to model.joblib...")
    joblib.dump(model, 'model.joblib')
    print("Training complete!")

if __name__ == "__main__":
    train_model()
