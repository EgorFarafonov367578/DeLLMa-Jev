"""DeLLMa: rank sampled state-action pairs, fit a utility, maximize expected utility."""

from collections import Counter
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from dellma.answers import RankingAnswer
from dellma.beliefs import BeliefDistribution, StateBeliefs
from dellma.llm import AnswerSource
from dellma.methods.base import Decision, Method, gather_answers
from dellma.methods.utility import AggregationConfig, decide_by_expected_utility, is_valid_ranking
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder
from dellma.sampling import (
    PerActionSampling,
    SamplingConfig,
    SamplingPlan,
    count_batches,
    plan_samples,
)


class DeLLMaConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["dellma"] = "dellma"
    temperature: float = 0.0
    sampling: SamplingConfig = PerActionSampling()
    aggregations: dict[str, AggregationConfig] = Field(min_length=1)


class DeLLMaRecord(BaseModel):
    plan: SamplingPlan
    rankings: list[RankingAnswer]


class DeLLMa(Method[SamplingPlan, DeLLMaRecord]):
    record_type = DeLLMaRecord
    needs_beliefs = True

    def __init__(self, config: DeLLMaConfig):
        self.config = config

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
        rankings = await gather_answers(
            llm.ask(
                f"{problem.id}/rank-{index}",
                prompts.ranking(problem, [plan.samples[i] for i in batch]),
                RankingAnswer,
                temperature=self.config.temperature,
            )
            for index, batch in enumerate(plan.batches)
        )
        return DeLLMaRecord(plan=plan, rankings=rankings)

    def decide(self, problem: DecisionProblem, record: DeLLMaRecord) -> dict[str, Decision]:
        actions = [sample.action for sample in record.plan.samples]
        rankings = [ranking.rank for ranking in record.rankings]
        return {
            name: decide_by_expected_utility(
                actions, record.plan.batches, rankings, problem.size, aggregation
            )
            for name, aggregation in self.config.aggregations.items()
        }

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
