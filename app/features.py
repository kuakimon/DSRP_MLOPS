"""Unica fuente de la transformacion de variables (API, scoring y monitoreo)."""
import pandas as pd


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["origTrxAmount"] = out["newbalanceOrig"] - out["oldbalanceOrg"]
    out["destTrxAmount"] = out["newbalanceDest"] - out["oldbalanceDest"]
    # Comercios sin saldo: 0, como indica el README de MLE3 para el entrenamiento.
    merchant = out["nameDest"].str.startswith("M")
    #out.loc[merchant, "destTrxAmount"] = 0
    out.loc[merchant, "destTrxAmount"] = float("nan")
    return out
