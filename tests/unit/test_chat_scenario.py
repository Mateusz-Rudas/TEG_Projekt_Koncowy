import pytest

from ai.rules import Reason
from chat.scenario import STEPS, first_step, follow_ups, resolve_step

OPTIONS = [option for step in STEPS.values() for option in step.options]


@pytest.mark.parametrize("option", OPTIONS, ids=lambda option: option.label)
def test_option_leads_to_step_or_known_reason(option):
    assert (option.next is None) != (option.case is None)
    if option.case:
        assert option.case["reason"] in set(Reason)
    elif option.next != "changed_mind":
        assert option.next in STEPS


def test_first_step_depends_on_delivery():
    assert first_step({"delivered": None}) == "topic_in_transit"
    assert first_step({"delivered": "2026-12-01"}) == "topic_delivered"


def test_sealed_media_adds_question_about_packaging():
    assert resolve_step("changed_mind", {"sealed_media": True}) == "opened"
    assert resolve_step("changed_mind", {"sealed_media": False}) == "used"


def test_follow_ups_always_offer_consultant():
    for outcome in ("withdrawal", "non_conformity", "no_grounds"):
        assert follow_ups(outcome)[-1][0] == "Chcę porozmawiać z człowiekiem"
