"""Decision problems of a domain: products, actions and the unknown state variables.

A domain (agriculture, stocks, ...) is fully described by a YAML config. Each decision problem
offers a subset of the domain's products; every action invests the whole budget into one product.
"""

from collections.abc import Iterable, Sequence
from itertools import combinations
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from dellma.context import ContextConfig
from dellma.ground_truth import GroundTruthConfig
from dellma.problem import Action, DecisionProblem, Product
from dellma.templating import render_string

MIN_PROBLEM_SIZE = 2


class ProductConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str | None = None

    @model_validator(mode="before")
    @classmethod
    def _from_bare_id(cls, value: Any) -> Any:
        return {"id": value} if isinstance(value, str) else value


class StateVariablesConfig(BaseModel):
    """State variables θ (paper §3.1): shared by all products, or one per product.

    Per-product names and descriptions are Jinja templates rendered with `product`.
    """

    model_config = ConfigDict(extra="forbid")

    shared: dict[str, str] = {}
    per_product: dict[str, str] = {}


class DomainConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    decision_maker: str
    system_prompt: str
    goal: str
    budget: int
    unit: str
    period: str
    explanation_hint: str
    decision_topic: str = "planting decisions"
    """Completes "a forecast of future state variables relevant to ..." in DeLLMa prompts; the
    default is the authors' text, which their Stocks prompts use as well."""
    products: list[ProductConfig]
    state_variables: StateVariablesConfig
    values_per_state_variable: int = 3
    state_values: dict[str, list[str]] = {}
    """Values of state variables fixed by the experimenter instead of enumerated by the LLM:
    variable name (a template of `state_variables`) -> its values. The LLM only gives its belief
    of each value, and the realized outcome is put on the grid by these labels."""
    stable_band: float | None = None
    """With fixed state values: a realized change within ± this share of zero is the value
    labelled stable (`realized.py`). Default of `dellma forecast-table` for the domain."""
    context: Annotated[ContextConfig, Field(discriminator="kind")]
    ground_truth: Annotated[GroundTruthConfig, Field(discriminator="kind")]

    @model_validator(mode="after")
    def _state_values_are_of_state_variables(self) -> "DomainConfig":
        names = self.state_variables.shared.keys() | self.state_variables.per_product.keys()
        if unknown := sorted(set(self.state_values) - names):
            raise ValueError(f"state_values of variables that are not state variables: {unknown}")
        return self


class Domain:
    def __init__(self, config: DomainConfig):
        self.config = config
        self.products = tuple(Product(p.id, p.name or p.id) for p in config.products)

    @property
    def goal(self) -> str:
        return render_string(self.config.goal, budget=self.config.budget)

    def problems(self) -> list[DecisionProblem]:
        """All subsets of at least two products, in the order the paper enumerates them."""
        sizes = range(MIN_PROBLEM_SIZE, len(self.products) + 1)
        return [
            self.problem(subset) for size in sizes for subset in combinations(self.products, size)
        ]

    def full_problem(self) -> DecisionProblem:
        return self.problem(self.products)

    def problem(self, products: Iterable[Product]) -> DecisionProblem:
        ordered = tuple(sorted(products, key=lambda product: product.id))
        return DecisionProblem(ordered, self._actions(ordered), self._state_variables(ordered))

    def _actions(self, products: Sequence[Product]) -> tuple[Action, ...]:
        budget, unit = self.config.budget, self.config.unit
        return tuple(
            Action(index, product, f"Action {index + 1}. {product.id}: {budget} {unit}")
            for index, product in enumerate(products)
        )

    def fixed_values(self, products: Sequence[Product]) -> dict[str, tuple[str, ...]]:
        """The experimenter's values of the state variables of a problem over `products` that
        have some (`DomainConfig.state_values`)."""
        config = self.config
        shared, per_product = config.state_variables.shared, config.state_variables.per_product
        fixed = {
            render_string(name): tuple(values)
            for name, values in config.state_values.items()
            if name in shared
        }
        for product in products:
            fixed |= {
                render_string(name, product=product): tuple(values)
                for name, values in config.state_values.items()
                if name in per_product
            }
        return fixed

    def _state_variables(self, products: Sequence[Product]) -> dict[str, str]:
        variables = dict(self.config.state_variables.shared)
        for product in products:
            for name, description in self.config.state_variables.per_product.items():
                variables[render_string(name, product=product)] = render_string(
                    description, product=product
                )
        return variables
