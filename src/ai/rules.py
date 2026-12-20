"""Regułowa ocena sprawy dla wersji demo (bez modelu językowego)."""

from datetime import date
from enum import StrEnum

from pydantic import BaseModel

from ai import terms


class Reason(StrEnum):
    CHANGED_MIND = "changed_mind"
    DEFECT = "defect"
    WARRANTY = "warranty"
    OTHER = "other"
    TRANSPORT_DAMAGE = "transport_damage"
    WRONG_ITEM = "wrong_item"
    NOT_DELIVERED = "not_delivered"
    REJECTED = "rejected"


class Outcome(StrEnum):
    WITHDRAWAL = "withdrawal"
    NON_CONFORMITY = "non_conformity"
    VOLUNTARY_RETURN = "voluntary_return"
    WARRANTY = "warranty"
    NO_GROUNDS = "no_grounds"
    UNCLEAR = "unclear"


class Facts(BaseModel):
    reason: Reason
    delivered: date | None  # None: przesyłka jeszcze nie dotarła
    used: bool = False
    user_damage: bool = False
    sealed_media_opened: bool = False


class Assessment(BaseModel):
    outcome: Outcome
    title: str
    explanation: str
    deadline: date | None = None
    sources: list[str] = []
    escalate: bool = False


# Źródła wpisane na sztywno; w etapie 1 zastąpi je wyszukiwanie (RAG).
LAW = "Ustawa o prawach konsumenta"
SHOP = "Regulamin sklepu KMS (fikcyjny), § 7: zwrot do 30 dni"


def assess(facts: Facts, today: date) -> Assessment:
    if facts.reason == Reason.WARRANTY:
        return Assessment(
            outcome=Outcome.WARRANTY,
            title="Gwarancja producenta",
            explanation="Gwarancję realizuje gwarant na warunkach z karty gwarancyjnej. "
            "Niezależnie od niej możesz reklamować towar u sprzedawcy.",
            sources=[f"{LAW}, rozdział o niezgodności towaru z umową"],
        )
    if facts.reason == Reason.DEFECT:
        return _assess_defect(facts, today)
    if facts.reason == Reason.CHANGED_MIND:
        return _assess_changed_mind(facts, today)
    if facts.reason in (Reason.TRANSPORT_DAMAGE, Reason.WRONG_ITEM):
        return _assess_delivery_problem(facts, today)
    if facts.reason == Reason.NOT_DELIVERED:
        explanation = (
            "Zamówienie nie ma jeszcze daty dostawy. Konsultant sprawdzi status przesyłki."
            if facts.delivered is None
            else "System pokazuje, że przesyłkę dostarczono. Konsultant wyjaśni to z przewoźnikiem."
        )
        return Assessment(
            outcome=Outcome.UNCLEAR,
            title="Sprawdzimy Twoją przesyłkę",
            explanation=explanation,
            escalate=True,
        )
    if facts.reason == Reason.REJECTED:
        return Assessment(
            outcome=Outcome.UNCLEAR,
            title="Odwołanie od decyzji",
            explanation="Przekażemy sprawę konsultantowi. Możesz też zwrócić się o bezpłatną "
            "pomoc do rzecznika konsumentów.",
            escalate=True,
        )
    return Assessment(
        outcome=Outcome.UNCLEAR,
        title="Sprawa wymaga konsultanta",
        explanation="Nie potrafię jednoznacznie zakwalifikować tego zgłoszenia.",
        escalate=True,
    )


def _assess_delivery_problem(facts: Facts, today: date) -> Assessment:
    # Uszkodzenie w transporcie i zła zawartość paczki: te same terminy co przy wadzie.
    assessment = _assess_defect(facts.model_copy(update={"user_damage": False}), today)
    if assessment.outcome != Outcome.NON_CONFORMITY:
        return assessment
    explanation = (
        "Za stan przesyłki dostarczanej przez sklep odpowiada sprzedawca. Zrób zdjęcia "
        "paczki i towaru; protokół od kuriera pomaga, ale nie jest warunkiem reklamacji."
        if facts.reason == Reason.TRANSPORT_DAMAGE
        else "Towar inny niż zamówiony lub niekompletny można reklamować. Zrób zdjęcie "
        "zawartości paczki."
    )
    return assessment.model_copy(update={"explanation": explanation})


def _assess_defect(facts: Facts, today: date) -> Assessment:
    if facts.delivered is None:
        return Assessment(
            outcome=Outcome.UNCLEAR,
            title="Przesyłka jeszcze w drodze",
            explanation="Zamówienie nie ma daty dostawy, więc sprawę sprawdzi konsultant.",
            escalate=True,
        )
    end = terms.liability_end(facts.delivered)
    if facts.user_damage:
        return Assessment(
            outcome=Outcome.NO_GROUNDS,
            title="Brak podstaw do reklamacji",
            explanation="Z odpowiedzi wynika, że uszkodzenie powstało po dostawie z winy "
            "użytkownika. Jeśli się z tym nie zgadzasz, przekaż sprawę konsultantowi.",
            sources=[f"{LAW}, art. 43b"],
        )
    if today > end:
        return Assessment(
            outcome=Outcome.NO_GROUNDS,
            title="Upłynął okres odpowiedzialności sprzedawcy",
            explanation="Od dostawy minęły ponad 2 lata. Sprawdź warunki gwarancji producenta.",
            deadline=end,
            sources=[f"{LAW}, art. 43c"],
        )
    return Assessment(
        outcome=Outcome.NON_CONFORMITY,
        title="Reklamacja: niezgodność towaru z umową",
        explanation="Możesz złożyć reklamację. W pierwszej kolejności przysługuje "
        "naprawa albo wymiana towaru.",
        deadline=end,
        sources=[f"{LAW}, art. 43c", f"{LAW}, art. 43d"],
    )


def _assess_changed_mind(facts: Facts, today: date) -> Assessment:
    if facts.sealed_media_opened:
        return Assessment(
            outcome=Outcome.NO_GROUNDS,
            title="Zwrot niemożliwy",
            explanation="Programów i nagrań w zapieczętowanym opakowaniu nie można zwrócić "
            "po jego otwarciu.",
            sources=[f"{LAW}, art. 38"],
        )

    delivered = facts.delivered
    deadline = terms.withdrawal_deadline(delivered) if delivered else None
    if deadline is None or today <= deadline:
        note = (
            " Towar nosi ślady używania, więc sklep może pomniejszyć zwrot o spadek wartości."
            if facts.used
            else ""
        )
        return Assessment(
            outcome=Outcome.WITHDRAWAL,
            title="Możesz odstąpić od umowy",
            explanation="Nie musisz podawać przyczyny." + note,
            deadline=deadline,
            sources=[f"{LAW}, art. 27", f"{LAW}, art. 34"],
        )

    voluntary = terms.voluntary_return_deadline(delivered)
    if today <= voluntary and not facts.used:
        return Assessment(
            outcome=Outcome.VOLUNTARY_RETURN,
            title="Dobrowolny zwrot według regulaminu KMS",
            explanation="Ustawowy termin minął, ale sklep przyjmuje nieużywany towar do 30 dni.",
            deadline=voluntary,
            sources=[SHOP],
        )
    return Assessment(
        outcome=Outcome.NO_GROUNDS,
        title="Brak podstaw do zwrotu",
        explanation="Ustawowy termin minął, a warunki dobrowolnego zwrotu "
        "(do 30 dni, towar nieużywany) nie są spełnione.",
        sources=[f"{LAW}, art. 27", SHOP],
    )
