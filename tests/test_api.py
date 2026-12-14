from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").status_code == 200


def test_predict():
    body = {"type": "TRANSFER", "amount": 181, "oldbalanceOrg": 181, "newbalanceOrig": 0,
            "oldbalanceDest": 0, "newbalanceDest": 0, "nameDest": "C553264065"}
    r = client.post("/predict", json=body)
    assert r.status_code == 200
    assert 0 <= r.json()["fraud_probability"] <= 1


def test_invalid_type():
    assert client.post("/predict", json={"type": "X"}).status_code == 422
