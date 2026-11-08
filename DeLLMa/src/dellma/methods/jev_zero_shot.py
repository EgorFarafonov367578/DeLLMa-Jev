"""Zero-shot with Jev instead of an LLM: Jev reads the problem (context, goal, actions) and gives
the probability of each action in one `choice` question; the most probable action is chosen."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from dellma.jev import Jev
from dellma.llm import AnswerSource
from dellma.methods.base import SINGLE_VARIANT, Decision, Method
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder


class JevZeroShotConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["jev_zero_shot"] = "jev_zero_shot"
    """The Jev model is chosen with --jev."""

    @property
    def uses_jev(self) -> bool:
        return True


class JevZeroShotRecord(BaseModel):
    probabilities: list[float]
    """Jev's probability of each action, in action order."""


class JevZeroShot(Method[None, JevZeroShotRecord]):
    record_type = JevZeroShotRecord

    def __init__(self, config: JevZeroShotConfig, jev: Jev | None = None):
        self.config = config
        self._jev = jev

    async def elicit(
        self, problem: DecisionProblem, plan: None, llm: AnswerSource, prompts: PromptBuilder
    ) -> JevZeroShotRecord:
        if self._jev is None:
            raise ValueError("Jev zero-shot needs a Jev client")
        probabilities = await choose_action(
            self._jev, problem, prompts.problem_statement(problem), prompts
        )
        return JevZeroShotRecord(probabilities=probabilities)

    def decide(self, problem: DecisionProblem, record: JevZeroShotRecord) -> dict[str, Decision]:
        return {SINGLE_VARIANT: most_probable(record.probabilities)}

    def planned_calls(self, problem: DecisionProblem) -> int:
        return 1


async def choose_action(
    jev: Jev, problem: DecisionProblem, state: str, prompts: PromptBuilder
) -> list[float]:
    """Jev's probability of each action (in action order) of being the one to take."""
    labels = [action.label for action in problem.actions]
    probabilities = await jev.choice(
        f"{problem.id}/choice", state, prompts.jev_decision_question(), labels
    )
    return [probabilities[label] for label in labels]


def most_probable(probabilities: list[float]) -> Decision:
    """The most probable action (the first on ties); the probabilities are its utilities."""
    best = max(range(len(probabilities)), key=probabilities.__getitem__)
    return Decision(best, tuple(probabilities))
