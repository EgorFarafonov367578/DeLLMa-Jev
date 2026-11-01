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
from dellma.jev import JevConfig, JevFactory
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


class LLMUtility(BaseModel):
    """The paper's step 3: the LLM ranks the pairs of each minibatch."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["llm"] = "llm"
    temperature: float = 0.0


class DeLLMaConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["dellma"] = "dellma"
    forecasting: Annotated[LLMForecasting | JevConfig, Field(discriminator="kind")] = (
        LLMForecasting()
    )
    """Where the probabilities of the state values come from; the values themselves are always
    enumerated by the LLM."""
    sampling: SamplingConfig = PerActionSampling()
    utility: Annotated[LLMUtility | JevConfig, Field(discriminator="kind")] = LLMUtility()
    """Who orders the state-action pairs of each minibatch: the LLM, or Jev by scoring each pair."""
    aggregations: dict[str, AggregationConfig] = Field(min_length=1)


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

    def __init__(self, config: DeLLMaConfig, jevs: JevFactory | None = None):
        self.config = config
        if isinstance(config.forecasting, JevConfig):
            self.forecasting_jev = config.forecasting.model
        self._utility_jev = (
            jevs(config.utility.model) if jevs and isinstance(config.utility, JevConfig) else None
        )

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
            case JevConfig():
                rankings = await gather_answers(
                    self._jev_scores(problem, batch, prompts) for batch in batches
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
        self, problem: DecisionProblem, batch: list[StateActionSample], prompts: PromptBuilder
    ) -> JevScores:
        if self._utility_jev is None:
            raise ValueError("This DeLLMa method scores pairs with Jev, but got no Jev client")
        scores = await self._utility_jev.scores(
            prompts.problem_statement(problem),
            [prompts.jev_pair_utility(problem, sample) for sample in batch],
            UTILITY_LEVELS,
        )
        return JevScores(scores=scores)

    def planned_calls(self, problem: DecisionProblem) -> int:
        return count_batches(self.config.sampling, problem.size)

    def diagnostics(self, record: DeLLMaRecord) -> Counter[str]:
        batches_and_ranks = zip(record.plan.batches, record.rankings, strict=True)
        return Counter(
            rankings=len(record.rankings),
            invalid_rankings=sum(
                not is_valid_ranking(ranking.rank, len(batch))
                for batch, ranking in batches_and_ranks
            ),
        )
