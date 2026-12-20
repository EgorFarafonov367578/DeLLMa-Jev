"""Pydantic models of what the LLM answers. Their JSON schemas are sent as structured output.

Answers derived from `StructuredAnswer` have a schema known in advance, so the API enforces it
(strict mode). Answers whose keys the model invents itself (e.g. values of a state variable)
cannot be described in strict mode; they are requested in JSON mode and validated locally.
"""

import json
import re
from collections.abc import Callable, Mapping, Sequence
from typing import Annotated, Any, Literal, get_args

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    Field,
    RootModel,
    create_model,
    field_validator,
    model_validator,
)

from dellma.beliefs import Belief
from dellma.problem import Action, Product


class StructuredAnswer(BaseModel):
    pass


class DecisionAnswer(StructuredAnswer):
    decision: str
    explanation: str

    @classmethod
    def for_actions(cls, actions: Sequence[Action]) -> type["DecisionAnswer"]:
        """The decision must be one of the action labels, e.g. 'Action 1. apple: 10 acres'."""
        labels = tuple(action.label for action in actions)
        return create_model(cls.__name__, __base__=cls, decision=(Literal[labels], ...))

    @field_validator("decision", mode="before")
    @classmethod
    def _match_label_case_insensitively(cls, value: Any) -> Any:
        labels = get_args(cls.model_fields["decision"].annotation)
        if not isinstance(value, str) or not labels:
            return value
        return {label.lower(): label for label in labels}.get(value.strip().lower(), value)


class UnknownFactor(BaseModel):
    factor: str
    description: str
    """How the factor could affect the outcome of the actions."""


class UnknownFactorsAnswer(StructuredAnswer):
    """The first step of cot-jev: only the factors, so that the LLM cannot decide in it."""

    unknown_factors: list[UnknownFactor]


class RankingAnswer(StructuredAnswer):
    decision: str
    rank: list[int]
    explanation: str


class FreeformAnswer(RootModel[dict[str, Any]]):
    """Any JSON object, e.g. the unknown factors listed in the first chain-of-thought step."""


def state_beliefs_answer(
    variables: Sequence[str],
    values_per_variable: int,
    fixed_values: Mapping[str, Sequence[str]] = {},
) -> type[BaseModel]:
    """Variable -> `values_per_variable` plausible values, each with a verbal belief. A variable
    of `fixed_values` gets beliefs over exactly its given values instead. A JSON-mode answer
    that comes back in another wrapping is unwrapped first (`_unwrap_beliefs`)."""
    fields: dict[str, Any] = {
        f"variable_{index}": (
            _over_values(fixed_values[name]) if name in fixed_values else dict[str, Belief],
            Field(
                alias=name,
                min_length=len(fixed_values[name]) if name in fixed_values else values_per_variable,
                max_length=len(fixed_values[name]) if name in fixed_values else values_per_variable,
            ),
        )
        for index, name in enumerate(variables)
    }
    return create_model(
        "StateBeliefsAnswer",
        __validators__={"unwrap": model_validator(mode="before")(_unwrap_beliefs(variables))},
        **fields,
    )


def _unwrap_beliefs(variables: Sequence[str]) -> Callable[[Any], Any]:
    """The beliefs of `variables` as a plain object. In JSON mode a model may wrap them: the
    whole object under one key (as an object or as a string), every variable's object as a
    string, or the variables named with underscores instead of spaces."""
    spelled = {_squash(name): name for name in variables}
    names = [
        name
        for key, name in spelled.items()
        if sum(_squash(other) == key for other in variables) == 1
    ]
    canonical = {_squash(name): name for name in names}

    def unwrap(data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        if len(data) == 1:
            ((key, only),) = data.items()
            if _squash(key) not in spelled:
                if isinstance(only, dict):
                    return unwrap(only)
                if isinstance(only, str) and (inside := _json_object(only)) is not None:
                    return unwrap(inside)
        unwrapped = {}
        for key, value in data.items():
            key = canonical.get(_squash(str(key)), key)
            unwrapped[key] = _json_object(value) or value if isinstance(value, str) else value
        return unwrapped

    return unwrap


def _squash(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _json_object(text: str) -> dict[str, Any] | None:
    try:
        value = json.loads(text)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def _over_values(values: Sequence[str]) -> type:
    """Beliefs over exactly `values`; the model's keys are matched to them ignoring case and
    surrounding whitespace."""
    canonical = {value.strip().lower(): value for value in values}

    def match_keys(data: Any) -> Any:
        if isinstance(data, dict):
            return {
                canonical.get(str(key).strip().lower(), key): belief for key, belief in data.items()
            }
        return data

    def in_grid_order(beliefs: dict[str, Belief]) -> dict[str, Belief]:
        """The beliefs over exactly `values`, in the grid's order."""
        if set(beliefs) != set(values):
            raise ValueError(f"the values must be exactly {list(values)}, not {list(beliefs)}")
        return {value: beliefs[value] for value in values}

    return Annotated[dict[str, Belief], BeforeValidator(match_keys), AfterValidator(in_grid_order)]


def report_summary_answer(products: Sequence[Product]) -> type[StructuredAnswer]:
    """Overall summary, one summary per product, and the market factors."""
    product_fields: dict[str, Any] = {
        f"product_{index}": (str, Field(alias=product.id)) for index, product in enumerate(products)
    }
    return create_model(
        "ReportSummaryAnswer",
        __base__=StructuredAnswer,
        summary=(str, ...),
        **product_fields,
        factors=(list[str], ...),
    )
