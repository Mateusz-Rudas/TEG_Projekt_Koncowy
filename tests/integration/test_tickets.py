import pytest
from fastapi.testclient import TestClient

from api.main import app, store

client = TestClient(app)
CASE = {"order_id": "KMS-1005", "reason": "defect", "description": "Nie gra"}


@pytest.fixture(autouse=True)
def clean_store():
    store.reset()


def test_created_ticket_has_details():
    created = client.post("/tickets", json=CASE)

    assert created.status_code == 201
    assert created.json()["status"] == "przyjęte"
    assert created.json()["product"] == "Słuchawki Nimbus Pro"
    assert created.json()["sources"]
    assert client.get("/tickets").json()[0] == created.json()


def test_second_open_ticket_for_order_is_rejected():
    client.post("/tickets", json=CASE)

    assert client.post("/tickets", json=CASE).status_code == 409


def test_withdrawn_ticket_allows_a_new_one_and_blocks_changes():
    number = client.post("/tickets", json=CASE).json()["number"]

    assert client.post(f"/tickets/{number}/withdraw").json()["status"] == "wycofane"
    assert client.post(f"/tickets/{number}/comments", json={"text": "x"}).status_code == 409
    assert client.post("/tickets", json=CASE).status_code == 201


def test_comment_is_added_to_open_ticket():
    response = client.post("/tickets/ZG-0002/comments", json={"text": "Dosyłam zdjęcia"})

    assert response.json()["comments"] == ["Dosyłam zdjęcia"]


def test_empty_comment_and_unknown_ticket():
    assert client.post("/tickets/ZG-0002/comments", json={"text": ""}).status_code == 422
    assert client.post("/tickets/ZG-9999/withdraw").status_code == 404


def test_orders_show_days_left_for_withdrawal():
    orders = {order["id"]: order for order in client.get("/orders").json()}

    assert orders["KMS-1005"]["days_left"] >= 9
    assert orders["KMS-1002"]["days_left"] is None
    assert orders["KMS-1006"]["days_left"] is None
