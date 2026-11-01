"""Jev (TypeSafe AI) via routerai: a decision model that answers typed questions with
probabilities instead of text. DeLLMa can use it in two steps:

- forecasting: one `choice` question per state variable over the values the LLM enumerated;
- utility: one `score` question per state-action pair of a minibatch.

Any routerai decisions model with the same API works too, e.g. cloudflare/clef
(https://routerai.ru/docs/guides/overview/decisions/overview). Calls are logged to a transcript
and replayed from it by call id, like the LLM's.
"""

import asyncio
import logging
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx2
from pydantic import BaseModel, ConfigDict, JsonValue
from typesafe_sdk import AsyncTypeSafeClient, Choice, Score, SystemOneResponse

from dellma.beliefs import StateBeliefs
from dellma.llm import TranscriptMismatchError, read_api_key
from dellma.transcript import JevEntry, Transcript, Usage

ROUTERAI_API = "https://routerai.ru/api"
PROBABILITY_DIGITS = 2
"""The probabilities are shown in DeLLMa's ranking prompts."""
MAX_CONCURRENT_REQUESTS = 8

logger = logging.getLogger(__name__)


class JevConfig(BaseModel):
    """A preset in configs/jevs."""

    model_config = ConfigDict(extra="forbid")

    name: str
    model: str
    """A routerai decisions model, e.g. typesafe/jev-1.13."""


type Question = Choice | Score


class Jev:
    def __init__(
        self,
        config: JevConfig,
        transcript: Transcript,
        env_file: Path,
        transport: httpx2.AsyncBaseTransport | None = None,
    ):
        self.config = config
        self._transcript = transcript
        self._env_file = env_file
        self._transport = transport
        self._slots = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async def state_probabilities(
        self, call_id: str, context: str, variables: Mapping[str, str], values: StateBeliefs
    ) -> StateBeliefs:
        """`variables`: state variable -> description; `values`: the LLM's forecast, whose
        values (not beliefs) become the options."""
        names = list(values.root)
        questions = {
            f"v{index}": _choice_question(name, variables[name], values.root[name])
            for index, name in enumerate(names)
        }

        def probabilities(response: SystemOneResponse) -> JsonValue:
            return {
                name: _rounded(response.answers[f"v{index}"].probabilities, values.root[name])
                for index, name in enumerate(names)
            }

        return StateBeliefs(await self._ask(call_id, context, questions, probabilities))

    async def choice(
        self, call_id: str, state: str, question: str, options: Sequence[str]
    ) -> dict[str, float]:
        """Probability of each option."""
        questions = {"q": Choice(instructions=question, criteria=dict.fromkeys(options))}
        return await self._ask(
            call_id, state, questions, lambda response: dict(response.answers["q"].probabilities)
        )

    async def scores(
        self, call_id: str, state: str, questions: Sequence[str], levels: Sequence[str]
    ) -> list[float]:
        """Expected level of each question on the rubric `levels` (0 = the first level)."""
        criteria = list(levels)
        named = {
            f"q{index}": Score(instructions=question, criteria=criteria)
            for index, question in enumerate(questions)
        }
        return await self._ask(
            call_id, state, named, lambda response: [response.answers[q].score for q in named]
        )

    async def _ask(
        self,
        call_id: str,
        state: str,
        questions: Mapping[str, Question],
        answer_of: Callable[[SystemOneResponse], Any],
    ) -> Any:
        """The answer (what `answer_of` extracts from the response) is logged under `call_id`;
        asking again with the same id replays it."""
        logged_questions = {name: q.model_dump(mode="json") for name, q in questions.items()}
        if (entry := self._transcript.answered(call_id)) is not None:
            if not isinstance(entry, JevEntry) or (entry.state, entry.questions) != (
                state,
                logged_questions,
            ):
                raise TranscriptMismatchError(
                    f"{call_id}: the logged Jev request differs from the current one, so the "
                    "run's inputs have changed. Start a new run."
                )
            return entry.answer
        async with self._slots, self._client() as client:
            response = await client.system_one(state=state, questions=questions)
        answer = answer_of(response)
        self._transcript.append(
            JevEntry(
                call_id=call_id,
                model=response.model,
                state=state,
                questions=logged_questions,
                answer=answer,
                usage=Usage(
                    calls=1,
                    prompt_tokens=response.usage.input_tokens or 0,
                    completion_tokens=response.usage.output_tokens or 0,
                ),
                finished_at=datetime.now(UTC),
            )
        )
        return answer

    def _client(self) -> AsyncTypeSafeClient:
        return AsyncTypeSafeClient(
            base_url=ROUTERAI_API,
            api_key=read_api_key(self._env_file),
            model=self.config.model,
            transport=self._transport,
        )


type JevFactory = Callable[[JevConfig, Transcript], Jev]
"""Creates a Jev client that logs to (and replays from) the given transcript."""


def _choice_question(name: str, description: str, values: Mapping[str, object]) -> Choice:
    return Choice(
        instructions=f"The most likely value of '{name}': {description}",
        criteria={value: None for value in values},
    )


def _rounded(probabilities: Mapping[str, float], values: Mapping[str, object]) -> dict[str, float]:
    return {value: round(probabilities[value], PROBABILITY_DIGITS) for value in values}
