"""Requiere MLFLOW_TRACKING_URI, MLFLOW_TRACKING_USERNAME y MLFLOW_TRACKING_PASSWORD (DagsHub)."""
import joblib
import mlflow
import mlflow.catboost
from mlflow import MlflowClient

mlflow.set_experiment("fraude-paysim")
model = joblib.load("app/f1_best_model.pkl")
with mlflow.start_run(run_name="f1_best_model"):
    mlflow.log_params(model.get_params())
    mlflow.log_metrics({"oot_f1": 0.6642, "oot_precision": 0.9941, "oot_recall": 0.4987})
    mlflow.log_artifact("app/f1_best_model.pkl")
    #info = mlflow.catboost.log_model(model, name="model", registered_model_name="fraude_catboost")
    info = mlflow.catboost.log_model(model, artifact_path="model", registered_model_name="fraude_catboost")
MlflowClient().set_registered_model_alias("fraude_catboost", "champion", info.registered_model_version)
