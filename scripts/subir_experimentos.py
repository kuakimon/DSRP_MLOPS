"""Sube a MLflow la comparacion de PyCaret y los estudios de Optuna (solo lectura).

Uso: python -m scripts.subir_experimentos /optuna
"""
import glob
import json
import sqlite3
import sys

import mlflow

# Transcrito del README de DSRP_MLE3 (notebook 02): modelo -> (F1, PR-AUC)
PYCARET = {
    "CatBoost": (0.8150, 0.8636),
    "KNN": (0.7896, 0.7198),
    "Decision Tree": (0.7806, 0.6099),
    "XGBoost": (0.6029, 0.4865),
    "Regresion logistica": (0.5403, 0.5317),
    "Gradient Boosting": (0.2261, 0.1327),
}


def subir_pycaret():
    mlflow.set_experiment("fraude-automl")
    for modelo, (f1, pr_auc) in PYCARET.items():
        with mlflow.start_run(run_name=modelo):
            mlflow.set_tag("origen", "resultados PyCaret del README de DSRP_MLE3")
            mlflow.log_metrics({"f1": f1, "pr_auc": pr_auc})


def decodificar(valor, distribucion):
    d = json.loads(distribucion)
    nombre, attrs = d["name"], d["attributes"]
    if nombre == "CategoricalDistribution":
        return attrs["choices"][int(valor)]
    if nombre.startswith("Int"):
        return int(valor)
    return valor


def subir_optuna(carpeta):
    mlflow.set_experiment("fraude-optuna")
    archivos = sorted(glob.glob(f"{carpeta}/*.db"))
    if not archivos:
        sys.exit(f"No hay archivos .db en {carpeta}")
    for ruta in archivos:
        con = sqlite3.connect(f"file:{ruta}?mode=ro&immutable=1", uri=True)
        base = ruta.replace("\\", "/").split("/")[-1]
        for study_id, estudio in con.execute("select study_id, study_name from studies"):
            metrica = "pr_auc" if "prauc" in estudio else "f1"
            with mlflow.start_run(run_name=f"{estudio} ({base})"):
                mlflow.set_tag("origen", base)
                trials = con.execute(
                    "select t.trial_id, t.number, v.value from trials t "
                    "join trial_values v on v.trial_id = t.trial_id "
                    "where t.study_id = ? and t.state = 'COMPLETE' order by t.number",
                    (study_id,),
                ).fetchall()
                for trial_id, numero, valor in trials:
                    params = {
                        n: decodificar(v, d)
                        for n, v, d in con.execute(
                            "select param_name, param_value, distribution_json "
                            "from trial_params where trial_id = ?",
                            (trial_id,),
                        )
                    }
                    with mlflow.start_run(run_name=f"trial_{numero}", nested=True):
                        mlflow.log_params(params)
                        mlflow.log_metric(metrica, valor)
                if trials:
                    mlflow.log_metric(f"mejor_{metrica}", max(t[2] for t in trials))
                print(base, estudio, len(trials), "trials subidos", flush=True)
        con.close()


if __name__ == "__main__":
    subir_pycaret()
    subir_optuna(sys.argv[1])
