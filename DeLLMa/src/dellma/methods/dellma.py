"""DeLLMa: rank sampled state-action pairs, fit a utility, maximize expected utility.

The config follows the paper's steps: `forecasting` (step 2, probabilities of the state values),
`sampling`, `utility` (step 3, who orders the pairs of each minibatch) and `aggregations` (step 4).
"""

from collections import Counter
from collections.abc import Sequence
from typing import Annotated, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from dellma.answers import RankingAnswer
from dellma.beliefs import BeliefDistribution, StateBeliefs
from dellma.forecasting import ForecastControl
from dellma.jev import Jev
from dellma.llm import AnswerSource
from dellma.methods.base import Decision, Method, gather_answers
from dellma.methods.utility import AggregationConfig, decide_by_expected_utility, is_valid_ranking
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder
from dellma.sampling import (
    PerActionSampling,
    SamplingConfig,
    SamplingPlan,
    StateActionSample,
    count_batches,
    plan_samples,
)

UTILITY_LEVELS = ("very bad", "bad", "neutral", "good", "very good")
"""Jev's rubric for the outcome of one state-action pair, worst first."""


class LLMForecasting(BaseModel):
    """The paper's step 2: the LLM's verbal beliefs ("likely", ...) become probabilities."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["llm"] = "llm"


class JevForecasting(BaseModel):
    """Jev gives the probabilities of the values the LLM enumerated (the Jev model is chosen
    with --jev)."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["jev"] = "jev"


class UniformForecasting(BaseModel):
    """Equal probabilities over the values the LLM enumerated (a non-informative forecast)."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["uniform"] = "uniform"


class OracleJevForecasting(BaseModel):
    """A control for the Jev forecast: Jev's probabilities, but the realized value of every
    observed state variable gets the largest one (`forecasting.oracle_beliefs`)."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["jev_oracle"] = "jev_oracle"


class ShuffledJevForecasting(BaseModel):
    """A control for the Jev forecast: Jev's probabilities shuffled over the values of every
    state variable (`forecasting.shuffled_beliefs`), one order per `draw`."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["jev_shuffled"] = "jev_shuffled"
    draw: int = Field(1, ge=1)


class LLMUtility(BaseModel):
    """The paper's step 3: the LLM ranks the pairs of each minibatch."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["llm"] = "llm"
    temperature: float = 0.0


class JevUtility(BaseModel):
    """Jev scores each pair of a minibatch; the pairs are ordered by score."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["jev"] = "jev"


class DeLLMaConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["dellma"] = "dellma"
    forecasting: Annotated[
        LLMForecasting
        | JevForecasting
        | UniformForecasting
        | OracleJevForecasting
        | ShuffledJevForecasting,
        Field(discriminator="kind"),
    ] = LLMForecasting()
    """Where the probabilities of the state values come from; the values themselves are always
    enumerated by the LLM."""
    sampling: SamplingConfig = PerActionSampling()
    utility: Annotated[LLMUtility | JevUtility, Field(discriminator="kind")] = LLMUtility()
    """Who orders the state-action pairs of each minibatch: the LLM, or Jev by scoring each pair."""
    aggregations: dict[str, AggregationConfig] = Field(min_length=1)

    @property
    def uses_jev(self) -> bool:
        return (
            self.forecast_control is not None
            or isinstance(self.forecasting, JevForecasting)
            or isinstance(self.utility, JevUtility)
        )

    @property
    def forecast_control(self) -> ForecastControl | None:
        """The control the Jev forecast is put through, if the state forecast is one."""
        match self.forecasting:
            case OracleJevForecasting():
                return ForecastControl(kind="oracle")
            case ShuffledJevForecasting(draw=draw):
                return ForecastControl(kind="shuffled", draw=draw)
            case _:
                return None


class JevScores(BaseModel):
    """Jev's score of each pair of a minibatch, in minibatch order."""

    scores: list[float]

    @property
    def rank(self) -> list[int]:
        """Pair numbers (from 1) by descending score, like an LLM ranking; ties keep their order."""
        order = sorted(range(len(self.scores)), key=lambda index: -self.scores[index])
        return [index + 1 for index in order]


class DeLLMaRecord(BaseModel):
    plan: SamplingPlan
    rankings: list[RankingAnswer | JevScores]


class DeLLMa(Method[SamplingPlan, DeLLMaRecord]):
    record_type = DeLLMaRecord
    needs_beliefs = True

    def __init__(self, config: DeLLMaConfig, jev: Jev | None = None):
        self.config = config
        self.forecasts_with_jev = isinstance(
            config.forecasting, JevForecasting | OracleJevForecasting | ShuffledJevForecasting
        )
        self.forecast_control = config.forecast_control
        self.forecasts_uniformly = isinstance(config.forecasting, UniformForecasting)
        self._jev = jev

    def plan(
        self, problem: DecisionProblem, beliefs: StateBeliefs | None, rng: np.random.RandomState
    ) -> SamplingPlan:
        if beliefs is None:
            raise ValueError("DeLLMa samples states from the state forecast; none was given")
        distribution = BeliefDistribution.from_beliefs(beliefs, problem.state_variables)
        return plan_samples(self.config.sampling, distribution, problem.size, rng)

    async def elicit(
        self,
        problem: DecisionProblem,
        plan: SamplingPlan,
        llm: AnswerSource,
        prompts: PromptBuilder,
    ) -> DeLLMaRecord:
        batches = [[plan.samples[i] for i in batch] for batch in plan.batches]
        match self.config.utility:
            case LLMUtility(temperature=temperature):
                rankings: Sequence[RankingAnswer | JevScores] = await gather_answers(
                    llm.ask(
                        f"{problem.id}/rank-{index}",
                        prompts.ranking(problem, batch),
                        RankingAnswer,
                        temperature=temperature,
                    )
                    for index, batch in enumerate(batches)
                )
            case JevUtility():
                statement = prompts.problem_statement(problem)
                rankings = await gather_answers(
                    self._jev_scores(
                        f"{problem.id}/score-{index}", statement, problem, batch, prompts
                    )
                    for index, batch in enumerate(batches)
                )
        return DeLLMaRecord(plan=plan, rankings=list(rankings))

    def decide(self, problem: DecisionProblem, record: DeLLMaRecord) -> dict[str, Decision]:
        actions = [sample.action for sample in record.plan.samples]
        rankings = [ranking.rank for ranking in record.rankings]
        return {
            name: decide_by_expected_utility(
                actions, record.plan.batches, rankings, problem.size, aggregation
            )
            for name, aggregation in self.config.aggregations.items()
        }

    async def _jev_scores(
        self,
        call_id: str,
        statement: str,
        problem: DecisionProblem,
        batch: list[StateActionSample],
        prompts: PromptBuilder,
    ) -> JevScores:
        """`statement`: the problem statement, Jev's `state`, the same for every minibatch."""
        if self._jev is None:
            raise ValueError("This DeLLMa method scores pairs with Jev, but got no Jev client")
        scores = await self._jev.scores(
            call_id,
            statement,
            [prompts.jev_pair_utility(problem, sample) for sample in batch],
            UTILITY_LEVELS,
        )
        return JevScores(scores=scores)

    def planned_calls(self, problem: DecisionProblem) -> int:
        return count_batches(self.config.sampling, problem.size)

    def diagnostics(self, record: DeLLMaRecord) -> Counter[str]:
        return ranking_diagnostics(record.plan.batches, record.rankings)


def ranking_diagnostics(
    batches: Sequence[Sequence[int]], rankings: Sequence[RankingAnswer | JevScores]
) -> Counter[str]:
    """The rankings a run asked for, and how many of them were not a ranking of their batch."""
    return Counter(
        rankings=len(rankings),
        invalid_rankings=sum(
            not is_valid_ranking(ranking.rank, len(batch))
            for batch, ranking in zip(batches, rankings, strict=True)
        ),
    )
