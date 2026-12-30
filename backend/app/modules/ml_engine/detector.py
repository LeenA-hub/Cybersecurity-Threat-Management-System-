
import joblib

from pathlib import Path
from functools import lru_cache
import numpy as np


MODEL_PATH = Path(__file__).with_name("model.joblib")


@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "ML model not found. Run train.py first."
        )

    return joblib.load(MODEL_PATH)


def analyze_network_event(event):

    model = load_model()

    protocol_mapping = {
        "TCP": 0,
        "UDP": 1,
        "ICMP": 2
    }

    protocol_code = protocol_mapping.get(
        (event.protocol or "").upper(),
        0
    )

    features = np.array([[
        event.bytes_transferred or 0,
        event.duration or 0,
        event.source_port or 0,
        event.destination_port or 0,
        protocol_code
    ]])

    prediction = int(model.predict(features)[0])
    anomaly_score = float(model.decision_function(features)[0])

    return {
        "event_id": event.id,
        "is_anomaly": prediction == -1,
        "anomaly_score": round(anomaly_score, 4),
        "model": "Isolation Forest",
        "interpretation": (
            "Unusual network behavior detected"
            if prediction == -1
            else "Network behavior within learned baseline"
        )
    }
