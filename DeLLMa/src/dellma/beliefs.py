"""State forecasting (paper §3.2, Algorithm 1): verbal beliefs -> distribution over states."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

import numpy as np
from pydantic import RootModel

Belief = Literal[
    "very likely", "likely", "somewhat likely", "somewhat unlikely", "unlikely", "very unlikely"
]

BELIEF_SCORES: dict[Belief, int] = {
    "very likely": 6,
    "likely": 5,
    "somewhat likely": 4,
    "somewhat unlikely": 3,
    "unlikely": 2,
    "very unlikely": 1,
}

State = dict[str, str]
Likelihood = Belief | float
"""A verbal belief of the LLM, or a probability given by Jev."""


class StateBeliefs(RootModel[dict[str, dict[str, Likelihood]]]):
    """The forecast: state variable -> plausible value -> likelihood."""

    def for_variables(self, variables: Iterable[str]) -> dict[str, dict[str, Likelihood]]:
        return {variable: self.root[variable] for variable in variables}


@dataclass(frozen=True)
class Marginal:
    values: tuple[str, ...]
    probabilities: tuple[float, ...]

    @classmethod
    def from_beliefs(cls, beliefs: dict[str, Likelihood]) -> "Marginal":
        weights = [_weight(likelihood) for likelihood in beliefs.values()]
        total = sum(weights)
        return cls(values=tuple(beliefs), probabilities=tuple(w / total for w in weights))


class BeliefDistribution:
    """π^LLM(θ | C): independent marginals, one per state variable."""

    def __init__(self, marginals: dict[str, Marginal]):
        self._marginals = marginals

    @classmethod
    def from_beliefs(cls, beliefs: StateBeliefs, variables: Iterable[str]) -> "BeliefDistribution":
        """Keeps the variable order of the forecast; sampling consumes the RNG in that order."""
        wanted = set(variables)
        return cls(
            {
                variable: Marginal.from_beliefs(values)
                for variable, values in beliefs.root.items()
                if variable in wanted
            }
        )

    def sample(self, rng: np.random.RandomState) -> State:
        return {
            variable: marginal.values[rng.choice(len(marginal.values), p=marginal.probabilities)]
            for variable, marginal in self._marginals.items()
        }


def _weight(likelihood: Likelihood) -> float:
    return BELIEF_SCORES[likelihood] if isinstance(likelihood, str) else likelihood
