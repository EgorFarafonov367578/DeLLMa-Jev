"""Chain-of-thought baseline: unknown factors -> their likelihoods -> decision (paper §4)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from dellma.answers import DecisionAnswer, FreeformAnswer
from dellma.llm import AnswerSource
from dellma.methods.base import SINGLE_VARIANT, Decision, Method
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder


class ChainOfThoughtConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["cot"] = "cot"
    temperature: float = 0.5


class ChainOfThoughtRecord(BaseModel):
    factors: dict[str, Any]
    likelihoods: dict[str, Any]
    answer: DecisionAnswer


class ChainOfThought(Method[None, ChainOfThoughtRecord]):
    record_type = ChainOfThoughtRecord

    def __init__(self, config: ChainOfThoughtConfig):
        self.config = config

    async def elicit(
        self, problem: DecisionProblem, plan: None, llm: AnswerSource, prompts: PromptBuilder
    ) -> ChainOfThoughtRecord:
        temperature = self.config.temperature
        factors = await llm.ask(
            f"{problem.id}/factors",
            prompts.cot_factors(problem),
            FreeformAnswer,
            temperature=temperature,
        )
        likelihoods = await llm.ask(
            f"{problem.id}/likelihoods",
            prompts.cot_likelihoods(problem, factors.root),
            FreeformAnswer,
            temperature=temperature,
        )
        answer = await llm.ask(
            f"{problem.id}/decision",
            prompts.cot_decision(problem, factors.root, likelihoods.root),
            DecisionAnswer.for_actions(problem.actions),
            temperature=temperature,
        )
        return ChainOfThoughtRecord(
            factors=factors.root, likelihoods=likelihoods.root, answer=answer
        )

    def decide(self, problem: DecisionProblem, record: ChainOfThoughtRecord) -> dict[str, Decision]:
        action = problem.action_index(record.answer.decision)
        return {SINGLE_VARIANT: Decision.one_hot(action, problem.size)}

    def planned_calls(self, problem: DecisionProblem) -> int:
        return 3
