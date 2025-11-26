from app.main import app


def test_health_check(client):
    response = client.get("/v1/health")
    assert response.status_code == 200
    assert response.json()["status"].startswith("Warehouse Knowledge Assistant")
