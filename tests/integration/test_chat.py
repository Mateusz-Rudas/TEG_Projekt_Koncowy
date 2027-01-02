import pytest
from fastapi.testclient import TestClient

from api.chat import get_agent
from api.fake_agent import FakeAgent
from api.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def fresh_agent():
    """Każdy test dostaje nową atrapę, bez rozmów z poprzednich testów."""
    agent = FakeAgent()
    app.dependency_overrides[get_agent] = lambda: agent
    yield
    app.dependency_overrides.pop(get_agent)


def send(message, session_id="rozmowa-1", **extra):
    return client.post("/chat", json={"session_id": session_id, "message": message, **extra})


def test_agent_asks_first_and_then_answers_with_sources():
    first = send("Laptop się wyłącza", order_id="KMS-1002")
    second = send("Nie, nic się nie stało", order_id="KMS-1002")

    assert first.status_code == 200
    assert first.json()["session_id"] == "rozmowa-1"
    assert first.json()["state"] == "asking"
    assert first.json()["missing_facts"] == ["user_damage"]
    assert second.json()["state"] == "answered"
    assert second.json()["assessment"]["outcome"] == "non_conformity"
    assert second.json()["sources"]


def test_sessions_are_independent():
    send("Laptop się wyłącza", session_id="a")

    assert send("Telewizor nie działa", session_id="b").json()["state"] == "asking"


def test_customer_can_ask_for_a_human():
    body = send("Chcę rozmawiać z konsultantem").json()

    assert body["state"] == "escalated"
    assert body["assessment"]["escalate"] is True


def test_unknown_order_returns_404():
    response = send("Dzień dobry", order_id="KMS-9999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Nie ma takiego zamówienia"}


@pytest.mark.parametrize(
    "body",
    [
        {"session_id": "a", "message": ""},
        {"session_id": "a", "message": "x" * 1001},
        {"message": "Dzień dobry"},
    ],
)
def test_invalid_request_returns_422(body):
    assert client.post("/chat", json=body).status_code == 422


def test_agent_failure_returns_503_without_details():
    response = send("/awaria")

    assert response.status_code == 503
    assert response.json() == {"detail": "Asystent jest chwilowo niedostępny. Spróbuj ponownie."}
