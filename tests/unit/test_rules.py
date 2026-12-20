from datetime import date, timedelta

import pytest

from ai import terms
from ai.rules import Facts, Outcome, Reason, assess

TODAY = date(2026, 12, 1)


def facts(reason, days_ago, **kwargs):
    return Facts(reason=reason, delivered=TODAY - timedelta(days=days_ago), **kwargs)


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        (facts(Reason.CHANGED_MIND, 5), Outcome.WITHDRAWAL),
        (facts(Reason.CHANGED_MIND, 14), Outcome.WITHDRAWAL),
        (facts(Reason.CHANGED_MIND, 20), Outcome.VOLUNTARY_RETURN),
        (facts(Reason.CHANGED_MIND, 20, used=True), Outcome.NO_GROUNDS),
        (facts(Reason.CHANGED_MIND, 31), Outcome.NO_GROUNDS),
        (facts(Reason.CHANGED_MIND, 3, sealed_media_opened=True), Outcome.NO_GROUNDS),
        (facts(Reason.DEFECT, 400), Outcome.NON_CONFORMITY),
        (facts(Reason.DEFECT, 800), Outcome.NO_GROUNDS),
        (facts(Reason.DEFECT, 10, user_damage=True), Outcome.NO_GROUNDS),
        (facts(Reason.WARRANTY, 10), Outcome.WARRANTY),
        (facts(Reason.OTHER, 10), Outcome.UNCLEAR),
        (Facts(reason=Reason.CHANGED_MIND, delivered=None), Outcome.WITHDRAWAL),
        (Facts(reason=Reason.DEFECT, delivered=None), Outcome.UNCLEAR),
        (facts(Reason.TRANSPORT_DAMAGE, 2), Outcome.NON_CONFORMITY),
        (facts(Reason.TRANSPORT_DAMAGE, 800), Outcome.NO_GROUNDS),
        (facts(Reason.WRONG_ITEM, 2, user_damage=True), Outcome.NON_CONFORMITY),
        (facts(Reason.NOT_DELIVERED, 3), Outcome.UNCLEAR),
        (facts(Reason.REJECTED, 30), Outcome.UNCLEAR),
    ],
)
def test_assess(case, expected):
    assert assess(case, TODAY).outcome == expected


def test_withdrawal_deadline_moves_from_weekend_to_monday():
    # 14 dni od soboty 7.11 to sobota 21.11.
    assert terms.withdrawal_deadline(date(2026, 11, 7)) == date(2026, 11, 23)


def test_liability_end_handles_leap_day():
    assert terms.liability_end(date(2028, 2, 29)) == date(2030, 2, 28)
