"""Answers whose values the model chooses, validated against the values it was given."""

import json

import pytest
from pydantic import ValidationError

from dellma.answers import state_beliefs_answer

GRID = ["decrease (more than 5%)", "stable (within 5%)", "increase (more than 5%)"]


def test_beliefs_over_fixed_values_need_exactly_those_values():
    answer = state_beliefs_answer(
        ["apple price change", "climate condition"], 3, {"apple price change": GRID}
    )
    valid = {
        "apple price change": {
            "Stable (within 5%)": "likely",
            "decrease (more than 5%) ": "unlikely",
            "INCREASE (more than 5%)": "somewhat likely",
        },
        "climate condition": {"drought": "likely", "normal": "somewhat likely", "wet": "unlikely"},
    }
    beliefs = answer.model_validate(valid).model_dump(by_alias=True)
    assert (
        list(beliefs["apple price change"]) == GRID
    )  # the model's keys are matched to the given values
    with pytest.raises(ValidationError, match="exactly"):
        answer.model_validate(
            {
                **valid,
                "apple price change": {
                    "decrease": "likely",
                    "stable": "likely",
                    "increase": "likely",
                },
            }
        )
    with pytest.raises(ValidationError):
        answer.model_validate(
            {**valid, "apple price change": {GRID[0]: "likely", GRID[1]: "likely"}}
        )


def test_without_fixed_values_any_values_of_the_right_number_do():
    answer = state_beliefs_answer(["climate condition"], 3)
    beliefs = answer.model_validate(
        {"climate condition": {"drought": "likely", "normal": "likely", "wet": "likely"}}
    )
    assert list(beliefs.model_dump(by_alias=True)["climate condition"]) == [
        "drought",
        "normal",
        "wet",
    ]


def test_a_beliefs_answer_in_another_wrapping_is_unwrapped():
    variables = ["climate condition", "apple price change"]
    answer = state_beliefs_answer(variables, 3)
    beliefs = {
        "climate condition": {"drought": "likely", "normal": "somewhat likely", "wet": "unlikely"},
        "apple price change": {"down": "likely", "same": "somewhat likely", "up": "unlikely"},
    }
    # everything as a string under one key (qwen3.7-flash, JSON mode)
    wrapped = {
        "state": json.dumps(
            {
                "climate_condition": json.dumps(beliefs["climate condition"]),
                "apple_price_change": json.dumps(beliefs["apple price change"]),
            }
        )
    }
    assert answer.model_validate(wrapped).model_dump(by_alias=True) == beliefs
    assert (
        answer.model_validate({"state": json.dumps(beliefs)}).model_dump(by_alias=True) == beliefs
    )
    # the same object under one key, not as a string
    assert answer.model_validate({"state": beliefs}).model_dump(by_alias=True) == beliefs
    # one variable alone is an answer, not a wrapping
    alone = state_beliefs_answer(["climate condition"], 3)
    assert alone.model_validate({"climate condition": beliefs["climate condition"]})
    # a string that is not an object stays what it is, and so fails validation as before
    with pytest.raises(ValidationError):
        answer.model_validate({"climate condition": "drought is likely"})
    with pytest.raises(ValidationError):
        answer.model_validate(
            {"climate_condition": beliefs["climate condition"]}
        )  # one variable missing
