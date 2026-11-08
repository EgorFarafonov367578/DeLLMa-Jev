"""Pydantic models of what the LLM answers. Their JSON schemas are sent as structured output.

Answers derived from `StructuredAnswer` have a schema known in advance, so the API enforces it
(strict mode). Answers whose keys the model invents itself (e.g. values of a state variable)
cannot be described in strict mode; they are requested in JSON mode and validated locally.
"""

from collections.abc import Sequence
from typing import Any, Literal, get_args

from pydantic import BaseModel, Field, RootModel, create_model, field_validator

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


def state_beliefs_answer(variables: Sequence[str], values_per_variable: int) -> type[BaseModel]:
    """Variable -> `values_per_variable` plausible values, each with a verbal belief."""
    fields: dict[str, Any] = {
        f"variable_{index}": (
            dict[str, Belief],
            Field(alias=name, min_length=values_per_variable, max_length=values_per_variable),
        )
        for index, name in enumerate(variables)
    }
    return create_model("StateBeliefsAnswer", **fields)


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
