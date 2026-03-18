from fastapi.testclient import TestClient
from src.main import app

def test_health_check():
    # Using 'with' triggers the lifespan startup/shutdown events!
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy", "model_loaded": True}

def test_predict_success():
    with TestClient(app) as client:
        payload = {"sqft": 1500, "bedrooms": 3, "age": 10}
        response = client.post("/predict", json=payload)
        
        # If this fails, we can print the error detail from the API
        assert response.status_code == 200, f"Failed with detail: {response.text}"
        assert "predicted_price" in response.json()

def test_predict_invalid_data():
    with TestClient(app) as client:
        # Passing a string instead of a number for sqft
        payload = {"sqft": "large", "bedrooms": 3, "age": 10}
        response = client.post("/predict", json=payload)
        assert response.status_code == 422