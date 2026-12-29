"""Sztywny scenariusz rozmowy. Zastąpi go agent.

Każdy krok to pytanie i odpowiedzi do wyboru. Odpowiedź prowadzi do kolejnego kroku
(``next``) albo kończy wywiad i podaje fakty do oceny (``case``).
"""

from typing import NamedTuple


class Option(NamedTuple):
    label: str
    next: str | None = None
    case: dict | None = None
    facts: dict | None = None  # fakty zapamiętane po drodze


class Step(NamedTuple):
    question: str
    options: list[Option]


def _done(reason: str, **extra) -> dict:
    return {"reason": reason, **extra}


STEPS: dict[str, Step] = {
    "topic_delivered": Step(
        "Czego dotyczy zgłoszenie?",
        [
            Option("Chcę zwrócić, rozmyśliłem(-am) się", next="changed_mind"),
            Option("Towar jest wadliwy", next="defect"),
            Option("Problem z przesyłką", next="delivery"),
            Option("Pytam o gwarancję producenta", case=_done("warranty")),
            Option("Sklep odrzucił moją reklamację", case=_done("rejected")),
            Option("Coś innego", case=_done("other")),
        ],
    ),
    "topic_in_transit": Step(
        "Czego dotyczy zgłoszenie?",
        [
            Option("Chcę zrezygnować z zamówienia", case=_done("changed_mind")),
            Option("Paczka nie dotarła", case=_done("not_delivered")),
            Option("Coś innego", case=_done("other")),
        ],
    ),
    "opened": Step(
        "Czy zapieczętowane opakowanie zostało otwarte?",
        [
            Option("Tak", next="used", facts={"opened": True}),
            Option("Nie", next="used", facts={"opened": False}),
        ],
    ),
    "used": Step(
        "Czy towar nosi ślady używania większego niż zwykłe sprawdzenie?",
        [
            Option("Tak, był używany", case=_done("changed_mind", used=True)),
            Option("Nie", case=_done("changed_mind", used=False)),
        ],
    ),
    "defect": Step(
        "Jak objawia się problem?",
        [
            Option("Nie włącza się", next="cause"),
            Option("Działa nieprawidłowo", next="cause"),
            Option("Uszkodzona obudowa lub ekran", next="cause"),
        ],
    ),
    "cause": Step(
        "Czy uszkodzenie powstało po dostawie z Twojej winy (upadek, zalanie)?",
        [
            Option("Tak", case=_done("defect", user_damage=True)),
            Option("Nie", next="preference"),
            Option("Nie wiem", case=_done("other")),
        ],
    ),
    "preference": Step(
        "Co wolisz w pierwszej kolejności?",
        [
            Option("Naprawę", case=_done("defect", preference="naprawa")),
            Option("Wymianę na nowy", case=_done("defect", preference="wymiana")),
        ],
    ),
    "delivery": Step(
        "Co jest nie tak z przesyłką?",
        [
            Option("Przyszła uszkodzona", case=_done("transport_damage")),
            Option("Dostałem(-am) inny towar", case=_done("wrong_item")),
            Option("Brakuje elementu zestawu", case=_done("wrong_item")),
            Option("Nie dotarła", case=_done("not_delivered")),
        ],
    ),
}


def first_step(order: dict) -> str:
    return "topic_delivered" if order["delivered"] else "topic_in_transit"


def resolve_step(name: str, order: dict) -> str:
    # O otwarcie opakowania pytamy tylko przy zapieczętowanym nośniku.
    if name == "changed_mind":
        return "opened" if order["sealed_media"] else "used"
    return name


# Dodatkowe pytania po ocenie. Treści demonstracyjne, do weryfikacji z przepisami.
_SEND_BACK = (
    "Jak odesłać towar?",
    "Zapakuj towar z akcesoriami, dołącz numer zamówienia i odeślij na adres sklepu. "
    "Przy odstąpieniu od umowy masz na to 14 dni od złożenia oświadczenia.",
)
_REFUND = (
    "Kiedy dostanę pieniądze?",
    "Przy odstąpieniu sklep ma 14 dni na zwrot płatności, ale może poczekać na towar "
    "albo dowód jego odesłania.",
)
_REPLY_TIME = (
    "Ile sklep ma czasu na odpowiedź?",
    "Na reklamację sklep powinien odpowiedzieć w ciągu 14 dni. Brak odpowiedzi w tym "
    "czasie oznacza co do zasady jej uznanie.",
)
_EVIDENCE = (
    "Co przygotować do zgłoszenia?",
    "Dowód zakupu (np. numer zamówienia), opis problemu i zdjęcia. Paragon nie jest "
    "jedynym możliwym dowodem zakupu.",
)
_CONSULTANT = (
    "Chcę porozmawiać z człowiekiem",
    "W demie nie ma czatu na żywo. Przycisk w karcie powyżej zapisuje sprawę dla konsultanta.",
)


def follow_ups(outcome: str) -> list[tuple[str, str]]:
    return {
        "withdrawal": [_SEND_BACK, _REFUND, _CONSULTANT],
        "voluntary_return": [_EVIDENCE, _CONSULTANT],
        "non_conformity": [_EVIDENCE, _REPLY_TIME, _CONSULTANT],
    }.get(outcome, [_CONSULTANT])
