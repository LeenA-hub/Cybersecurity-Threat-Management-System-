
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


# Reproducible synthetic training data
np.random.seed(42)

SAMPLES = 3000

# Simulated ordinary network traffic
bytes_transferred = np.random.lognormal(7, 1, SAMPLES)
duration = np.random.exponential(2, SAMPLES)
source_port = np.random.randint(1024, 65536, SAMPLES)

destination_port = np.random.choice(
    [22, 53, 80, 443, 8080],
    SAMPLES
)

protocol = np.random.choice(
    [0, 1, 2],
    SAMPLES,
    p=[0.75, 0.20, 0.05]
)

X = np.column_stack([
    bytes_transferred,
    duration,
    source_port,
    destination_port,
    protocol
])

# Build the anomaly detection pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("detector", IsolationForest(
        n_estimators=150,
        contamination=0.05,
        random_state=42
    ))
])

model.fit(X)

# Save trained model beside this script
model_path = Path(__file__).with_name("model.joblib")

joblib.dump(model, model_path)

print("WATCHTower ML model trained successfully.")
print(f"Training samples: {SAMPLES}")
print(f"Model saved to: {model_path}")
