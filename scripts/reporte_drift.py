"""Reporte de drift: referencia (step <= 400) vs produccion (step > 400).

Uso: python -m scripts.reporte_drift /data/PS_20174392719_1491204439457_log.csv
"""
import json
import sys

import joblib
import pandas as pd
from evidently.metric_preset import DataDriftPreset
from evidently.report import Report

from app.features import build_features

MUESTRA = 50_000

model = joblib.load("app/f1_best_model.pkl")
features = list(model.feature_names_)

df = pd.read_csv(sys.argv[1])
df = df[df["isFlaggedFraud"] == 0]


def preparar(parte):
    parte = parte.sample(min(MUESTRA, len(parte)), random_state=666)
    X = build_features(parte)[features]
    X["prediction_proba"] = model.predict_proba(X)[:, 1]
    return X.reset_index(drop=True)


reference = preparar(df[df["step"] <= 400])
current = preparar(df[df["step"] > 400])

report = Report(metrics=[DataDriftPreset()])
report.run(reference_data=reference, current_data=current)
report.save_html("monitoring/reporte_drift.html")

res = report.as_dict()["metrics"][0]["result"]
resumen = {
    "drifted_columns": res["number_of_drifted_columns"],
    "total_columns": res["number_of_columns"],
}
with open("app/drift.json", "w") as f:
    json.dump(resumen, f)
print(resumen)
