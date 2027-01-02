"""Endpoint rozmowy z agentem. Opis wejścia, wyjścia i błędów: `docs/kontrakt.md`."""

import logging
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from ai.schemas import Agent, ChatRequest, ChatResponse
from api.fake_agent import FakeAgent
from api.mock_shop import list_orders

logger = logging.getLogger(__name__)
router = APIRouter()

_agent = FakeAgent()  # w P8 podmieniamy na prawdziwego agenta


def get_agent() -> Agent:
    """Osobna funkcja, żeby testy mogły podstawić innego agenta."""
    return _agent


@router.post("/chat")
def chat(request: ChatRequest, agent: Annotated[Agent, Depends(get_agent)]) -> ChatResponse:
    if request.order_id is not None and all(
        order.id != request.order_id for order in list_orders(date.today())
    ):
        raise HTTPException(status_code=404, detail="Nie ma takiego zamówienia")
    try:
        return agent.run(request)
    except Exception as error:  # agent to zewnętrzna zależność: każdy jego błąd to 503
        logger.exception("Agent nie odpowiedział")
        raise HTTPException(
            status_code=503, detail="Asystent jest chwilowo niedostępny. Spróbuj ponownie."
        ) from error
