# Detección de fraude en transacciones (PaySim)

## a. Problema de ML y flujo
Clasificación binaria supervisada: predecir `isFraud`. Referencia: `step <= 400`; producción: `step > 400`.

```mermaid
flowchart LR
  A[PaySim CSV] --> B[Features] --> C[Optuna + MLflow] --> D[app/f1_best_model.pkl]
  D --> E[GitHub] --> F[GitHub Actions: test] --> G[Docker Hub]
  F --> H[Render: FastAPI]
  H --> I[Prometheus] --> J[Grafana]
  B --> K[Evidently: drift]
```

## b. Diccionario de features (POST /predict)
| Campo | Tipo | Descripción |
|---|---|---|
| type | string | CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER |
| amount | float | Monto de la transacción |
| oldbalanceOrg | float | Saldo del origen antes |
| newbalanceOrig | float | Saldo del origen después |
| oldbalanceDest | float | Saldo del destino antes |
| newbalanceDest | float | Saldo del destino después |
| nameDest | string | Destinatario; si empieza con M es comercio |

Derivadas: `origTrxAmount = newbalanceOrig - oldbalanceOrg`, `destTrxAmount = newbalanceDest - oldbalanceDest` (nulo en comercios).

## c. Flujo end to end, arquitectura y best model
CatBoost optimizado con Optuna (objetivo F1), umbral 0.5. Seleccionado por F1 en la muestra fuera de tiempo.

## d. Stack tecnológico
| Necesidad | Herramienta |
|---|---|
| Control de versiones | Git, GitHub Flow, Pull Requests |
| Infraestructura como código | Dockerfile, docker-compose.yml, render.yaml |
| Servicio | FastAPI, Uvicorn |
| Registro de imágenes y nube | Docker Hub, Render |
| CI/CD | GitHub Actions + deploy hook de Render |
| Experimentos | MLflow en DagsHub |
| Monitoreo | Prometheus, Grafana, Evidently |

### Métricas
| Modelo (producción) | F1 | Precision | Recall |
|---|---|---|---|
| f1_best_model | 0.6642 | 0.9941 | 0.4987 |

Aplicación: solicitudes, fraudes detectados, latencia, distribución del score, columnas con drift.

## e. Conclusiones
- El modelo genera muy pocos falsos positivos, pero detecta cerca de la mitad del fraude en producción.
- La tasa de fraude sube de 0.08 % a 0.65 % entre desarrollo y producción.
- Limitación: usa saldos posteriores a la transacción, así que sirve para detección posterior, no para bloqueo previo.
- Dataset sintético.

## Enlaces
- API: https://dsrp-mlops.onrender.com/docs
- Experimentos MLflow: https://dagshub.com/kevingonzalesc/DSRP_MLOPS.mlflow

## Monitoreo
![Prometheus](monitoring/capturas/prometheus.png)
![Grafana](monitoring/capturas/grafana.png)
![Evidently](monitoring/capturas/evidently.png)

Reporte completo: [reporte_drift.html](monitoring/reporte_drift.html)
