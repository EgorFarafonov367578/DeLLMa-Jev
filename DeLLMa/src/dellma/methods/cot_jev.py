"""Chain of thought with Jev deciding: the LLM reasons (system 2) through the first two CoT steps,
the unknown factors and the likelihoods of their values, but does not decide; Jev reads the
problem and that reasoning and gives the probability of each action (system 1).

Left to the authors' CoT prompts, LLMs often decide in the first step already (deepseek on
Stocks named an action in 115 of 120 problems) and Jev just repeats that choice. So both steps
tell the LLM not to decide, and the factors come in a strict schema with no room for a decision.
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from dellma.answers import FreeformAnswer, UnknownFactorsAnswer
from dellma.jev import Jev
from dellma.llm import AnswerSource
from dellma.methods.base import SINGLE_VARIANT, Decision, Method
from dellma.methods.jev_zero_shot import choose_action, most_probable
from dellma.problem import DecisionProblem
from dellma.prompting import SECTION_BREAK, PromptBuilder


class CotJevConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["cot_jev"] = "cot_jev"
    temperature: float = 0.5
    """Of the LLM's reasoning, as in `cot`. The Jev model is chosen with --jev."""

    @property
    def uses_jev(self) -> bool:
        return True


class CotJevRecord(BaseModel):
    factors: dict[str, Any]
    likelihoods: dict[str, Any]
    probabilities: list[float]
    """Jev's probability of each action, in action order."""


class CotJev(Method[None, CotJevRecord]):
    record_type = CotJevRecord

    def __init__(self, config: CotJevConfig, jev: Jev | None = None):
        self.config = config
        self._jev = jev

    async def elicit(
        self, problem: DecisionProblem, plan: None, llm: AnswerSource, prompts: PromptBuilder
    ) -> CotJevRecord:
        if self._jev is None:
            raise ValueError("cot-jev needs a Jev client")
        temperature = self.config.temperature
        answer = await llm.ask(
            f"{problem.id}/factors",
            prompts.cot_jev_factors(problem),
            UnknownFactorsAnswer,
            temperature=temperature,
        )
        factors = answer.model_dump()
        likelihoods = (
            await llm.ask(
                f"{problem.id}/likelihoods",
                prompts.cot_jev_likelihoods(problem, factors),
                FreeformAnswer,
                temperature=temperature,
            )
        ).root
        state = SECTION_BREAK.join(
            [prompts.problem_statement(problem), prompts.cot_reasoning(factors, likelihoods)]
        )
        probabilities = await choose_action(self._jev, problem, state, prompts)
        return CotJevRecord(factors=factors, likelihoods=likelihoods, probabilities=probabilities)

    def decide(self, problem: DecisionProblem, record: CotJevRecord) -> dict[str, Decision]:
        return {SINGLE_VARIANT: most_probable(record.probabilities)}

    def planned_calls(self, problem: DecisionProblem) -> int:
        """Two LLM calls and one Jev call."""
        return 3
