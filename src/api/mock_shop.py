"""Mock sklepu KMS. Daty liczone od dziś, żeby demo nie traciło aktualności."""

from datetime import date, timedelta

from pydantic import BaseModel

from ai import terms


class Order(BaseModel):
    id: str
    product: str
    kind: str
    price: float
    delivered: date | None
    sealed_media: bool = False
    days_left: int | None = None  # dni na odstąpienie od umowy


# (numer, produkt, rodzaj ilustracji, cena, dni od dostawy, zapieczętowany nośnik)
_ORDERS = [
    ("KMS-1006", "Smartwatch Orbit S", "watch", 799.0, None, False),
    ("KMS-1005", "Słuchawki Nimbus Pro", "headphones", 449.0, 5, False),
    ("KMS-1004", "Pakiet biurowy (pudełko z płytą)", "software", 299.0, 6, True),
    ("KMS-1003", "Ekspres do kawy Aroma 300", "coffee", 1299.0, 21, False),
    ("KMS-1002", "Laptop Vertex 15", "laptop", 3499.0, 240, False),
    ("KMS-1001", "Telewizor Lumen 55 cali", "tv", 2199.0, 900, False),
]


def _days_left(delivered: date | None, today: date) -> int | None:
    if delivered is None:
        return None
    days = (terms.withdrawal_deadline(delivered) - today).days
    return days if days >= 0 else None


def list_orders(today: date) -> list[Order]:
    orders = [
        Order(
            id=order_id,
            product=product,
            kind=kind,
            price=price,
            delivered=None if days is None else today - timedelta(days=days),
            sealed_media=sealed,
        )
        for order_id, product, kind, price, days, sealed in _ORDERS
    ]
    for order in orders:
        order.days_left = _days_left(order.delivered, today)
    return orders
