from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_health_allows_frontend_origin():
    response = client.get(
        "/health",
        headers={"Origin": "http://localhost:3000"}
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"

def test_sample_sports_quote_endpoint_returns_synthetic_quote():
    response = client.get("/sports/quotes/sample")
    assert response.status_code == 200
    data = response.json()
    assert data["market_id"] == "synthetic-market-001"
    assert data["event_name"] == "Synthetic example event (not live market data)"
    assert data["outcome"] == "Example outcome"
    assert data["price"] == 0.54
    assert "observed_at" in data
    assert data["observed_at"].endswith("Z")