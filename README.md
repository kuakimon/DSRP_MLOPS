# Detección de fraude en transacciones (PaySim)

## a. Problema de ML y flujo
Clasificación binaria supervisada: predecir `isFraud`. Referencia y entrenamiento: `step <= 400`; producción: `step > 400`.

```mermaid
flowchart LR
  subgraph Modelado
    A[PaySim CSV] --> B[Features] --> C[PyCaret + Optuna] --> D[app/f1_best_model.pkl]
    C --> M[MLflow en DagsHub]
  end
  subgraph CI/CD
    D --> E[GitHub] --> F[Jenkins: test y build]
    F --> G[Docker Hub]
    F -- deploy hook --> H[Render: FastAPI]
    E -- código --> H
  end
  subgraph Monitoreo
    N[API local: Docker Compose] --> I[Prometheus] --> J[Grafana]
    B --> K[Evidently: drift]
  end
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

Variables derivadas:
- `origTrxAmount = newbalanceOrig - oldbalanceOrg`
- `destTrxAmount = newbalanceDest - oldbalanceDest` (nulo en comercios)

## c. Flujo end to end, arquitectura y best model
1. Construcción de variables y experimentación con PyCaret y Optuna.
2. El mejor modelo se guarda en `app/` y se registra en MLflow con el alias `champion`.
3. Los cambios se integran a `main` mediante Pull Requests.
4. Jenkins ejecuta las pruebas, construye la imagen, la publica en Docker Hub y activa el despliegue.
5. Render construye el Dockerfile del repositorio y publica la API.
6. Prometheus, Grafana y Evidently permiten el monitoreo.

**Best model:** CatBoost optimizado con Optuna (objetivo F1), umbral 0.5.

## d. Stack tecnológico
| Necesidad | Herramienta |
|---|---|
| Control de versiones | Git, GitHub Flow, Pull Requests |
| Infraestructura como código | Dockerfile, Dockerfile.jenkins, docker-compose.yml, render.yaml |
| Librerías y servicio | Python 3.11, CatBoost, pandas, FastAPI, Uvicorn |
| Registro de imágenes y nube | Docker Hub, Render |
| CI/CD | Jenkins (Jenkinsfile) + deploy hook de Render |
| Experimentos | MLflow en DagsHub |
| Monitoreo | Prometheus, Grafana, Evidently |

### Métricas del modelo (producción)
| Modelo | F1 | Precision | Recall | PR-AUC |
|---|---|---|---|---|
| f1_best_model | 0.6642 | 0.9941 | 0.4987 | 0.5434 |

### Métricas de aplicación
Solicitudes, fraudes detectados, latencia, distribución del score y columnas con drift.

## Monitoreo
### Prometheus
![Prometheus](monitoring/capturas/prometheus.png)

### Grafana
![Grafana](monitoring/capturas/grafana.png)

### Evidently
![Evidently](monitoring/capturas/evidently.png)

[Reporte completo de drift](monitoring/reporte_drift.html) (descargar y abrir en el navegador).

## e. Conclusiones
- El modelo genera muy pocos falsos positivos, pero detecta cerca de la mitad del fraude en producción.
- La tasa de fraude sube de 0.08 % a 0.65 % entre desarrollo y producción.
- Usa saldos posteriores a la transacción, así que sirve para detección posterior, no para bloqueo previo.
- El dataset es sintético.

## Ejecución local
```bash
docker compose up -d --build
```
API en `localhost:8000/docs`, Prometheus en `localhost:9090` y Grafana en `localhost:3000`.

## Enlaces
- API: https://dsrp-mlops.onrender.com/docs
- Experimentos MLflow: https://dagshub.com/kevingonzalesc/DSRP_MLOPS.mlflow
