import pytest

from home_ai.router import LONG_QUESTION_WORDS, Target, route


@pytest.mark.parametrize(
    "question",
    [
        "How much was the water bill?",
        "Quant costa la sortida de l'escola?",
        "¿Cuándo vence el contrato de alquiler?",
    ],
)
def test_document_questions_stay_local_and_search(question: str) -> None:
    decision = route(question)
    assert decision.target is Target.LOCAL
    assert decision.needs_search
    assert any("privacy layer" in reason for reason in decision.reasons)


def test_complex_document_question_is_still_local() -> None:
    decision = route("Compare the electricity bills of October and November")
    assert decision.target is Target.LOCAL
    assert any("kept local anyway" in reason for reason in decision.reasons)


def test_complex_general_question_goes_to_cloud() -> None:
    decision = route("Explain how a heat pump works and why it saves energy")
    assert decision.target is Target.CLOUD
    assert not decision.needs_search


def test_long_question_goes_to_cloud() -> None:
    decision = route(" ".join(["word"] * (LONG_QUESTION_WORDS + 1)))
    assert decision.target is Target.CLOUD
    assert "long question" in decision.reasons[0]


def test_home_command_stays_local() -> None:
    decision = route("Turn off the kitchen lights")
    assert decision.target is Target.LOCAL
    assert decision.reasons == ["home control command (turn)"]


def test_simple_question_stays_local() -> None:
    decision = route("What time is it?")
    assert decision.target is Target.LOCAL
    assert "short simple question" in decision.reasons[0]


def test_empty_question_is_local_with_reason() -> None:
    decision = route("  ?! ")
    assert decision.target is Target.LOCAL
    assert decision.reasons
