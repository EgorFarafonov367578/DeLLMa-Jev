"""Baselines that ask for the decision directly: zero-shot and self-consistency."""

from collections import Counter
from collections.abc import Iterable
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from dellma.answers import DecisionAnswer
from dellma.llm import AnswerSource
from dellma.methods.base import SINGLE_VARIANT, Decision, Method, gather_answers
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder


class DirectConfig(BaseModel):
    """`samples: 1` at temperature 0 is zero-shot; more samples are self-consistency."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["direct"] = "direct"
    samples: int = Field(1, ge=1)
    temperature: float = 0.0


class DirectRecord(BaseModel):
    votes: list[DecisionAnswer]


class DirectPrompting(Method[None, DirectRecord]):
    record_type = DirectRecord

    def __init__(self, config: DirectConfig):
        self.config = config

    async def elicit(
        self, problem: DecisionProblem, plan: None, llm: AnswerSource, prompts: PromptBuilder
    ) -> DirectRecord:
        prompt = prompts.direct_decision(problem)
        answer_type = DecisionAnswer.for_actions(problem.actions)
        votes = await gather_answers(
            llm.ask(
                f"{problem.id}/answer-{index}",
                prompt,
                answer_type,
                temperature=self.config.temperature,
            )
            for index in range(self.config.samples)
        )
        return DirectRecord(votes=votes)

    def decide(self, problem: DecisionProblem, record: DirectRecord) -> dict[str, Decision]:
        label = majority_vote(vote.decision for vote in record.votes)
        return {SINGLE_VARIANT: Decision.one_hot(problem.action_index(label), problem.size)}

    def planned_calls(self, problem: DecisionProblem) -> int:
        return self.config.samples


def majority_vote(labels: Iterable[str]) -> str:
    """Most frequent label; ties go to the label that was voted for first."""
    return Counter(labels).most_common(1)[0][0]
