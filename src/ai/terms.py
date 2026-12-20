"""Deterministyczne wyliczanie terminów.

UPROSZCZENIE DEMO: przesuwamy tylko termin przypadający w sobotę lub niedzielę,
bez świąt. Przepisy trzeba zweryfikować w źródłach przed etapem 1.
"""

import calendar
from datetime import date, timedelta

WITHDRAWAL_DAYS = 14
VOLUNTARY_RETURN_DAYS = 30  # polityka fikcyjnego sklepu KMS
LIABILITY_YEARS = 2


def _skip_weekend(day: date) -> date:
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def withdrawal_deadline(delivered: date) -> date:
    return _skip_weekend(delivered + timedelta(days=WITHDRAWAL_DAYS))


def voluntary_return_deadline(delivered: date) -> date:
    return delivered + timedelta(days=VOLUNTARY_RETURN_DAYS)


def liability_end(delivered: date) -> date:
    year = delivered.year + LIABILITY_YEARS
    last_day = calendar.monthrange(year, delivered.month)[1]
    return date(year, delivered.month, min(delivered.day, last_day))
