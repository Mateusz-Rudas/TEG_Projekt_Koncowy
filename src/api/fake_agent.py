"""Atrapa agenta (P5): gotowe odpowiedzi zgodne z `docs/kontrakt.md`.

Pozwala testować resztę aplikacji, zanim powstanie prawdziwy agent (P8).
Wszystkie treści są wymyślone i nie zależą od zamówienia ani od prawa.

Jak wywołać poszczególne odpowiedzi:
- pierwsza wiadomość w rozmowie: `asking`,
- każda następna: `answered`,
- wiadomość ze słowem „konsultant” lub „człowiek” (też odmienionym): `escalated`,
- wiadomość `/awaria`: wyjątek, czyli błąd 503.
"""

from datetime import date

from ai.rules import Assessment, Outcome
from ai.schemas import ChatRequest, ChatResponse, Source

CRASH_COMMAND = "/awaria"
HUMAN_WORDS = ("konsultant", "człowiek")


class FakeAgent:
    """Spełnia protokół `ai.schemas.Agent`."""

    def __init__(self) -> None:
        self._started: set[str] = set()  # rozmowy, w których padło już pytanie

    def run(self, request: ChatRequest) -> ChatResponse:
        message = request.message.strip().lower()
        if message == CRASH_COMMAND:
            raise RuntimeError("Atrapa: wymuszona awaria agenta")
        if any(word in message for word in HUMAN_WORDS):
            return _escalated(request.session_id)
        if request.session_id not in self._started:
            self._started.add(request.session_id)
            return _asking(request.session_id)
        return _answered(request.session_id)


def _asking(session_id: str) -> ChatResponse:
    return ChatResponse(
        session_id=session_id,
        reply="[Atrapa] Rozumiem. Czy produkt był używany zgodnie z przeznaczeniem "
        "i czy nie został zalany lub uszkodzony?",
        state="asking",
        missing_facts=["user_damage"],
    )


def _answered(session_id: str) -> ChatResponse:
    title = "[Atrapa] Przykładowy przepis"
    return ChatResponse(
        session_id=session_id,
        reply="[Atrapa] Możesz złożyć reklamację. Najpierw przysługuje naprawa albo wymiana.",
        state="answered",
        assessment=Assessment(
            outcome=Outcome.NON_CONFORMITY,
            title="Reklamacja: niezgodność towaru z umową",
            explanation="[Atrapa] Przykładowe wyjaśnienie oceny.",
            deadline=date(2027, 4, 20),
            sources=[title],
        ),
        sources=[
            Source(
                title=title,
                fragment="[Atrapa] Tu pojawi się fragment przepisu z korpusu.",
                retrieved=date(2026, 12, 20),
            )
        ],
    )


def _escalated(session_id: str) -> ChatResponse:
    return ChatResponse(
        session_id=session_id,
        reply="[Atrapa] Przekazuję sprawę konsultantowi.",
        state="escalated",
        assessment=Assessment(
            outcome=Outcome.UNCLEAR,
            title="Sprawa wymaga konsultanta",
            explanation="[Atrapa] Przykładowe uzasadnienie eskalacji.",
            escalate=True,
        ),
    )
