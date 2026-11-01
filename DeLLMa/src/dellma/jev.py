"""Jev (TypeSafe AI) via routerai: a decision model that answers typed questions with
probabilities instead of text. DeLLMa can use it in two steps:

- forecasting: one `choice` question per state variable over the values the LLM enumerated;
- utility: one `score` question per state-action pair of a minibatch.

Any routerai decisions model with the same API works too, e.g. cloudflare/clef
(https://routerai.ru/docs/guides/overview/decisions/overview).
"""

import asyncio
import logging
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Literal

import httpx2
from pydantic import BaseModel, ConfigDict
from typesafe_sdk import AsyncTypeSafeClient, Choice, Score, SystemOneResponse

from dellma.beliefs import StateBeliefs
from dellma.llm import read_api_key

ROUTERAI_API = "https://routerai.ru/api"
PROBABILITY_DIGITS = 2
"""The probabilities are shown in DeLLMa's ranking prompts."""
MAX_CONCURRENT_REQUESTS = 8

logger = logging.getLogger(__name__)


class JevConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["jev"] = "jev"
    model: str
    """A routerai decisions model, e.g. typesafe/jev-1.13."""


class Jev:
    def __init__(
        self, model: str, env_file: Path, transport: httpx2.AsyncBaseTransport | None = None
    ):
        self.model = model
        self._env_file = env_file
        self._transport = transport
        self._slots = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async def state_probabilities(
        self, context: str, variables: Mapping[str, str], values: StateBeliefs
    ) -> StateBeliefs:
        """`variables`: state variable -> description; `values`: the LLM's forecast, whose
        values (not beliefs) become the options."""
        names = list(values.root)
        questions = {
            f"v{index}": _choice_question(name, variables[name], values.root[name])
            for index, name in enumerate(names)
        }
        response = await self._ask(context, questions)
        return StateBeliefs(
            {
                name: _rounded(response.answers[f"v{index}"].probabilities, values.root[name])
                for index, name in enumerate(names)
            }
        )

    async def choice(self, state: str, question: str, options: Sequence[str]) -> dict[str, float]:
        """Probability of each option."""
        response = await self._ask(
            state, {"q": Choice(instructions=question, criteria=dict.fromkeys(options))}
        )
        return dict(response.answers["q"].probabilities)

    async def scores(
        self, state: str, questions: Sequence[str], levels: Sequence[str]
    ) -> list[float]:
        """Expected level of each question on the rubric `levels` (0 = the first level)."""
        criteria = list(levels)
        response = await self._ask(
            state,
            {
                f"q{index}": Score(instructions=question, criteria=criteria)
                for index, question in enumerate(questions)
            },
        )
        return [response.answers[f"q{index}"].score for index in range(len(questions))]

    async def _ask(self, state: str, questions: Mapping[str, Choice | Score]) -> SystemOneResponse:
        async with self._slots, self._client() as client:
            response = await client.system_one(state=state, questions=questions)
        logger.debug("%s: %s", response.model, response.usage)
        return response

    def _client(self) -> AsyncTypeSafeClient:
        return AsyncTypeSafeClient(
            base_url=ROUTERAI_API,
            api_key=read_api_key(self._env_file),
            model=self.model,
            transport=self._transport,
        )


JevFactory = Callable[[str], Jev]


def _choice_question(name: str, description: str, values: Mapping[str, object]) -> Choice:
    return Choice(
        instructions=f"The most likely value of '{name}': {description}",
        criteria={value: None for value in values},
    )


def _rounded(probabilities: Mapping[str, float], values: Mapping[str, object]) -> dict[str, float]:
    return {value: round(probabilities[value], PROBABILITY_DIGITS) for value in values}
