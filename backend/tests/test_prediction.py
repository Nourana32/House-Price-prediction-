import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    # Using a context manager triggers FastAPI's lifespan (model loading)
    with TestClient(app) as c:
        yield c


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_happy_path(client):
    payload = {
        "location": "Wakad",
        "carpet_area_sqft": 950,
        "super_area_sqft": 1100,
        "floor_num": 3,
        "bathroom": 2,
        "balcony": 1,
        "furnishing": "Semi-Furnished",
        "transaction": "Resale",
        "ownership": "Freehold",
        "facing": "East",
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert "predicted_price" in body
    assert body["predicted_price"] >= 0


def test_predict_invalid_input(client):
    # missing required fields / bad types -> 422
    payload = {
        "location": "Wakad",
        "carpet_area_sqft": "not-a-number",
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
