"""A decision method plans (no LLM), elicits answers from the LLM, then decides by a fixed rule.

Keeping the three phases apart makes sampling reproducible, lets interrupted runs resume, and
lets recorded runs be re-scored offline.
"""

import asyncio
from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Awaitable, Iterable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np
from pydantic import BaseModel

from dellma.beliefs import StateBeliefs
from dellma.forecasting import ForecastControl, Forecaster
from dellma.llm import AnswerSource
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder
from dellma.workspace import Workspace

if TYPE_CHECKING:
    from dellma.config import ExperimentConfig

SINGLE_VARIANT = "default"


@dataclass(frozen=True)
class Decision:
    action: int
    utilities: tuple[float, ...]

    @classmethod
    def one_hot(cls, action: int, n_actions: int) -> "Decision":
        return cls(action, tuple(float(index == action) for index in range(n_actions)))


class Method[PlanT, RecordT: BaseModel](ABC):
    record_type: type[RecordT]
    needs_beliefs = False
    forecasts_with_jev = False
    """Whether Jev gives the probabilities of the state values."""
    forecasts_uniformly = False
    """Whether the state values get equal probabilities."""
    forecast_control: ForecastControl | None = None
    """The control a Jev state forecast is put through (`forecasting.ForecastControl`)."""

    def plan(
        self, problem: DecisionProblem, beliefs: StateBeliefs | None, rng: np.random.RandomState
    ) -> PlanT | None:
        return None

    @abstractmethod
    async def elicit(
        self,
        problem: DecisionProblem,
        plan: PlanT,
        llm: AnswerSource,
        prompts: PromptBuilder,
    ) -> RecordT: ...

    @abstractmethod
    def decide(self, problem: DecisionProblem, record: RecordT) -> dict[str, Decision]:
        """Decision per variant, e.g. DeLLMa-Pairs and DeLLMa-Top1 share one elicitation."""

    @abstractmethod
    def planned_calls(self, problem: DecisionProblem) -> int:
        """LLM calls needed to elicit `problem`, without retries."""

    def diagnostics(self, record: RecordT) -> Counter[str]:
        return Counter()

    async def prepare(
        self,
        workspace: Workspace,
        config: "ExperimentConfig",
        forecaster: Forecaster,
    ) -> None:
        """Runs once before planning. Most methods need nothing beyond the forecast the runner
        hands to `plan`; one that reads other runs or forecasts loads them here."""
        return None

    def analyze(
        self, records: Mapping[str, RecordT], problems: Mapping[str, DecisionProblem]
    ) -> BaseModel | None:
        """What a run shows beyond its scores, e.g. how its decisions depend on the forecast."""
        return None


async def gather_answers[T](calls: Iterable[Awaitable[T]]) -> list[T]:
    """Waits for every call before failing, so that finished answers reach the transcript."""
    results = await asyncio.gather(*calls, return_exceptions=True)
    for result in results:
        if isinstance(result, BaseException):
            raise result
    return results  # type: ignore[return-value]
