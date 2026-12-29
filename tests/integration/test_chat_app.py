"""Czat w Streamlit uruchamiany bez przeglądarki; API obsługuje TestClient."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from api.main import app
from chat import api_client

APP = Path(__file__).resolve().parents[2] / "src" / "chat" / "app.py"


@pytest.fixture(autouse=True)
def local_api(monkeypatch):
    client = TestClient(app)
    monkeypatch.setattr(
        api_client,
        "_request",
        lambda method, path, body=None: client.request(method, path, json=body).json(),
    )


def open_chat(order=None):
    chat = AppTest.from_file(str(APP), default_timeout=20)
    if order:
        chat.query_params["order"] = order
    return chat.run()


def test_start_screen_has_no_choices():
    chat = open_chat()

    assert not chat.exception
    assert len(chat.pills) == 0
    assert not chat.chat_input[0].disabled


def test_message_gets_reply_and_restart_clears_it():
    chat = open_chat()

    chat.chat_input[0].set_value("Nie gra lewe ucho").run()

    assert not chat.exception
    assert [m["role"] for m in chat.session_state["messages"]] == ["user", "assistant"]
    assert "nie jest jeszcze podłączony" in chat.session_state["messages"][1]["content"]

    next(b for b in chat.button if b.label == "Restart").click().run()

    assert chat.session_state["messages"] == []


def test_order_from_shop_is_shown():
    chat = open_chat("KMS-1005")

    assert any("Słuchawki Nimbus Pro" in m.value for m in chat.markdown)
