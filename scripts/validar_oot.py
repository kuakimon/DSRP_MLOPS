"""Uso: python -m scripts.validar_oot ruta/al/csv   (esperado segun MLE3: F1 ~0.664)"""
import sys

import joblib
import pandas as pd
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score

from app.features import build_features

model = joblib.load("app/f1_best_model.pkl")
print("features:", model.feature_names_, "categoricas:", model.get_cat_feature_indices())
df = pd.read_csv(sys.argv[1])
df = df[(df["step"] > 400) & (df["isFlaggedFraud"] == 0)]
p = model.predict_proba(build_features(df)[model.feature_names_])[:, 1]
y, pred = df["isFraud"], p >= 0.5
print("filas", len(df))
print("F1", f1_score(y, pred), "precision", precision_score(y, pred), "recall", recall_score(y, pred))
print("PR-AUC", average_precision_score(y, p))
