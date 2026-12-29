import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from ai.schemas import ChatRequest, ChatResponse

DOC = Path(__file__).parents[2] / "docs" / "kontrakt.md"


def _examples() -> list[dict]:
    """Przykłady JSON z opisu kontraktu: wejście, potem trzy odpowiedzi."""
    text = DOC.read_text(encoding="utf-8")
    return [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", text, re.DOTALL)]


def test_doc_has_request_and_three_responses():
    assert len(_examples()) == 4


def test_request_example_is_valid():
    request = ChatRequest.model_validate(_examples()[0])

    assert request.order_id == "KMS-1002"


def test_response_examples_are_valid():
    states = [ChatResponse.model_validate(example).state for example in _examples()[1:]]

    assert states == ["asking", "answered", "escalated"]


def test_answered_example_has_sources_and_assessment():
    answered = ChatResponse.model_validate(_examples()[2])

    assert answered.assessment is not None
    assert answered.sources[0].retrieved is not None


@pytest.mark.parametrize("message", ["", "x" * 1001])
def test_message_length_is_limited(message):
    with pytest.raises(ValidationError):
        ChatRequest(session_id="abc", message=message)


def test_optional_fields_have_defaults():
    request = ChatRequest(session_id="abc", message="Cześć")
    response = ChatResponse(session_id="abc", reply="Dzień dobry", state="asking")

    assert request.order_id is None
    assert response.sources == []
    assert response.assessment is None
