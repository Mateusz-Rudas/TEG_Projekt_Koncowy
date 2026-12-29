"""Zgłoszenia klienta. W demie trzymane w pamięci; znikają po restarcie."""

from datetime import date, timedelta
from enum import StrEnum

from pydantic import BaseModel


class Status(StrEnum):
    RECEIVED = "przyjęte"
    IN_PROGRESS = "w trakcie"
    RESOLVED = "rozpatrzone"
    WITHDRAWN = "wycofane"


OPEN_STATUSES = {Status.RECEIVED, Status.IN_PROGRESS}


class Ticket(BaseModel):
    number: str
    order_id: str
    product: str
    created: date
    status: Status
    title: str
    explanation: str
    description: str
    preference: str = ""
    deadline: date | None = None
    sources: list[str] = []
    comments: list[str] = []

    @property
    def is_open(self) -> bool:
        return self.status in OPEN_STATUSES


def example_tickets(today: date) -> list[Ticket]:
    """Przykładowe sprawy, żeby w demie było widać różne statusy."""
    return [
        Ticket(
            number="ZG-0001",
            order_id="KMS-1001",
            product="Telewizor Lumen 55 cali",
            created=today - timedelta(days=400),
            status=Status.RESOLVED,
            title="Reklamacja: niezgodność towaru z umową",
            explanation="Przykład: telewizor naprawiono i odesłano do klienta.",
            description="Na ekranie pojawił się pionowy pas.",
            preference="naprawa",
        ),
        Ticket(
            number="ZG-0002",
            order_id="KMS-1002",
            product="Laptop Vertex 15",
            created=today - timedelta(days=4),
            status=Status.IN_PROGRESS,
            title="Reklamacja: niezgodność towaru z umową",
            explanation="Przykład: laptop jest w serwisie.",
            description="Bateria rozładowuje się po godzinie.",
            preference="naprawa",
        ),
    ]


class TicketStore:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.items = example_tickets(date.today())

    def all(self) -> list[Ticket]:
        return list(reversed(self.items))

    def find(self, number: str) -> Ticket | None:
        return next((t for t in self.items if t.number == number), None)

    def open_for_order(self, order_id: str) -> Ticket | None:
        return next((t for t in self.items if t.order_id == order_id and t.is_open), None)

    def next_number(self) -> str:
        return f"ZG-{len(self.items) + 1:04d}"

    def add(self, ticket: Ticket) -> None:
        self.items.append(ticket)
