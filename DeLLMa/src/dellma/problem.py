"""Value objects of a decision problem P = (G, A, C): products, actions, state variables."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: str
    name: str


@dataclass(frozen=True)
class Action:
    index: int
    product: Product
    label: str


@dataclass(frozen=True)
class DecisionProblem:
    products: tuple[Product, ...]
    actions: tuple[Action, ...]
    state_variables: Mapping[str, str]

    @property
    def id(self) -> str:
        return "-".join(product.id.lower() for product in self.products)

    @property
    def size(self) -> int:
        return len(self.products)

    def action_index(self, label: str) -> int:
        for action in self.actions:
            if action.label == label:
                return action.index
        raise KeyError(f"{label!r} is not an action of problem {self.id}")


@dataclass(frozen=True)
class ProblemSelection:
    """Which problems to run: by number of actions and/or the first `limit` in canonical order."""

    sizes: frozenset[int] | None = None
    limit: int | None = None

    def apply(self, problems: Sequence[DecisionProblem]) -> list[DecisionProblem]:
        selected = [p for p in problems if self.sizes is None or p.size in self.sizes]
        return selected[: self.limit]
