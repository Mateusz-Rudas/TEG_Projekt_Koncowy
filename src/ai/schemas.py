"""Kontrakt między częścią AI a resztą aplikacji (bramka G1).

Po zmergowaniu zmieniamy go tylko wspólnym PR-em obu osób. Opis i przykłady:
`docs/kontrakt.md`.
"""

from datetime import date
from typing import Literal, Protocol

from pydantic import BaseModel, Field

from ai.rules import Assessment


class ChatRequest(BaseModel):
    """Jedna wiadomość klienta w rozmowie."""

    session_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=1000)
    order_id: str | None = None  # gdy None, agent szuka zamówienia sam


class Source(BaseModel):
    """Fragment przepisu lub regulaminu, na którym opiera się odpowiedź."""

    title: str
    fragment: str
    url: str | None = None
    retrieved: date | None = None  # data pobrania źródła


class ChatResponse(BaseModel):
    """Odpowiedź agenta na jedną wiadomość."""

    session_id: str
    reply: str
    state: Literal["asking", "answered", "escalated"]
    missing_facts: list[str] = []
    assessment: Assessment | None = None
    sources: list[Source] = []


class Agent(Protocol):
    """Wspólny interfejs atrapy (P5) i prawdziwego agenta (P8)."""

    def run(self, request: ChatRequest) -> ChatResponse: ...
