from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_orders_are_listed():
    assert len(client.get("/orders").json()) == 6


def test_recent_order_can_be_withdrawn():
    response = client.post("/cases/assess", json={"order_id": "KMS-1005", "reason": "changed_mind"})

    assert response.json()["outcome"] == "withdrawal"


def test_unknown_order_returns_404():
    response = client.post("/cases/assess", json={"order_id": "X", "reason": "defect"})

    assert response.status_code == 404
