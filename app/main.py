import json
import time
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, Response
from fastapi.responses import RedirectResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from pydantic import BaseModel, Field

from app.features import build_features

HERE = Path(__file__).parent
THRESHOLD = 0.5
model = joblib.load(HERE / "f1_best_model.pkl")
FEATURES = list(model.feature_names_)

REQUESTS = Counter("prediction_requests_total", "Predicciones solicitadas")
FRAUDS = Counter("prediction_fraud_total", "Predicciones marcadas como fraude")
LATENCY = Histogram("prediction_latency_seconds", "Latencia de predict")
SCORE = Histogram("prediction_score", "Probabilidad de fraude",
                  buckets=[0.001, 0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0])
DRIFT = Gauge("prediction_drift_columns", "Columnas con drift en el ultimo reporte Evidently")
drift_file = HERE / "drift.json"
if drift_file.exists():
    DRIFT.set(json.loads(drift_file.read_text())["drifted_columns"])


class Transaction(BaseModel):
    type: Literal["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"]
    amount: float = Field(ge=0)
    oldbalanceOrg: float = Field(ge=0)
    newbalanceOrig: float = Field(ge=0)
    oldbalanceDest: float = Field(ge=0)
    newbalanceDest: float = Field(ge=0)
    nameDest: str = Field(min_length=2)


app = FastAPI(title="Fraud detection API", version="1.0.0")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")

@app.get("/health")
def health():
    return {"status": "ok", "features": FEATURES}


@app.post("/predict")
def predict(tx: Transaction):
    start = time.perf_counter()
    X = build_features(pd.DataFrame([tx.model_dump()]))[FEATURES]
    proba = float(model.predict_proba(X)[0, 1])
    is_fraud = proba >= THRESHOLD
    REQUESTS.inc()
    FRAUDS.inc(int(is_fraud))
    SCORE.observe(proba)
    LATENCY.observe(time.perf_counter() - start)
    return {"fraud_probability": proba, "is_fraud": is_fraud, "threshold": THRESHOLD}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
