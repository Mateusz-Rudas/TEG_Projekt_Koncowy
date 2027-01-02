from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ai.rules import Assessment, Facts, Reason, assess
from api.chat import router as chat_router
from api.mock_shop import Order, list_orders
from api.tickets import Status, Ticket, TicketStore

app = FastAPI(title="Asystent reklamacji i zwrotów")
app.include_router(chat_router)
store = TicketStore()

MAX_COMMENTS = 20


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class CaseRequest(BaseModel):
    order_id: str
    reason: Reason
    used: bool = False
    user_damage: bool = False
    opened: bool = False
    description: str = Field(default="", max_length=1000)
    preference: Literal["", "naprawa", "wymiana"] = ""


class Comment(BaseModel):
    text: str = Field(min_length=1, max_length=500)


def _find_order(order_id: str) -> Order:
    for order in list_orders(date.today()):
        if order.id == order_id:
            return order
    raise HTTPException(status_code=404, detail="Nie ma takiego zamówienia")


def _assess_case(case: CaseRequest) -> Assessment:
    order = _find_order(case.order_id)
    facts = Facts(
        reason=case.reason,
        delivered=order.delivered,
        used=case.used,
        user_damage=case.user_damage,
        sealed_media_opened=order.sealed_media and case.opened,
    )
    return assess(facts, date.today())


def _open_ticket(number: str) -> Ticket:
    ticket = store.find(number)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Nie ma takiego zgłoszenia")
    if not ticket.is_open:
        raise HTTPException(status_code=409, detail="Zgłoszenie jest zamknięte")
    return ticket


@app.get("/health")
def health() -> Health:
    """Pozwala sprawdzić, że backend działa."""
    return Health()


@app.get("/orders")
def orders() -> list[Order]:
    return list_orders(date.today())


@app.post("/cases/assess")
def assess_case(case: CaseRequest) -> Assessment:
    return _assess_case(case)


@app.get("/tickets")
def tickets() -> list[Ticket]:
    return store.all()


@app.post("/tickets", status_code=201)
def create_ticket(case: CaseRequest) -> Ticket:
    order = _find_order(case.order_id)
    existing = store.open_for_order(order.id)
    if existing:
        raise HTTPException(status_code=409, detail=f"Otwarte zgłoszenie: {existing.number}")
    # Ocenę liczymy ponownie po stronie serwera, nie ufamy przeglądarce.
    assessment = _assess_case(case)
    ticket = Ticket(
        number=store.next_number(),
        order_id=order.id,
        product=order.product,
        created=date.today(),
        status=Status.RECEIVED,
        title=assessment.title,
        explanation=assessment.explanation,
        description=case.description,
        preference=case.preference,
        deadline=assessment.deadline,
        sources=assessment.sources,
    )
    store.add(ticket)
    return ticket


@app.post("/tickets/{number}/comments")
def add_comment(number: str, comment: Comment) -> Ticket:
    ticket = _open_ticket(number)
    if len(ticket.comments) >= MAX_COMMENTS:
        raise HTTPException(status_code=409, detail="Limit komentarzy został osiągnięty")
    ticket.comments.append(comment.text)
    return ticket


@app.post("/tickets/{number}/withdraw")
def withdraw_ticket(number: str) -> Ticket:
    ticket = _open_ticket(number)
    ticket.status = Status.WITHDRAWN
    return ticket
