"""Typed access to an OpenAI-compatible chat model: ask with a Pydantic type, get that type back."""

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, Protocol

from openai import AsyncOpenAI, ContentFilterFinishReasonError, LengthFinishReasonError
from pydantic import BaseModel, ConfigDict, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from dellma.answers import StructuredAnswer
from dellma.transcript import LLMEntry, Transcript, TranscriptEntry, Usage

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_S = 300
TRANSPORT_RETRIES = 8
INVALID_ANSWER_RETRIES = 3
BUSY_PROVIDER_CODES = (429, 503)
BUSY_RETRY_DELAYS_S = (2, 4, 8, 16, 32, 64)
"""An overloaded provider is waited out for about two minutes before the call fails."""
JSON_MODE_SUFFIX = "<json>"
"""Appended to the user message in JSON mode, as in the authors' code: some providers (Alibaba)
refuse `json_object` unless the messages mention JSON. The transcript logs the prompt without it."""


class LLMConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    model: str
    base_url: str = "https://routerai.ru/api/v1"
    provider: str | None = None
    reasoning: bool = False
    max_tokens: int = 4096
    structured_output: Literal["json_schema", "json_object"] = "json_schema"


@dataclass(frozen=True)
class Prompt:
    system: str
    user: str


class InvalidAnswerError(RuntimeError):
    pass


class TranscriptMismatchError(RuntimeError):
    pass


class EmptyCompletionError(ValueError):
    pass


class ProviderError(RuntimeError):
    """An error in the body of a 200 response: routerai reports upstream errors this way, so the
    SDK, which retries by HTTP status, does not see them."""

    def __init__(self, error: dict[str, Any]):
        provider = (error.get("metadata") or {}).get("provider_name") or "provider"
        super().__init__(f"{provider}: {error.get('message')} (code {error.get('code')})")
        self.busy = error.get("code") in BUSY_PROVIDER_CODES


class RefusalError(ValueError):
    pass


_INVALID_ANSWER_ERRORS = (
    ValidationError,
    LengthFinishReasonError,
    ContentFilterFinishReasonError,
    EmptyCompletionError,
    RefusalError,
)


@dataclass(frozen=True)
class _Outcome:
    answer: BaseModel | None
    usage: Usage
    error: str | None


class AnswerSource(Protocol):
    """Anything that answers prompts with typed answers; the LLM below, or a fake in tests."""

    async def ask[T: BaseModel](
        self, call_id: str, prompt: Prompt, answer_type: type[T], *, temperature: float
    ) -> T: ...


type LLMFactory = Callable[[Transcript], AnswerSource]
"""Creates an answer source that logs to (and replays from) the given transcript."""


class _Secrets(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    llm_api_key: SecretStr


class MissingApiKeyError(RuntimeError):
    pass


def read_api_key(env_file: Path) -> str:
    try:
        secrets = _Secrets(_env_file=env_file)  # type: ignore[call-arg]
    except ValidationError as error:
        raise MissingApiKeyError(f"Set LLM_API_KEY in {env_file} or the environment") from error
    return secrets.llm_api_key.get_secret_value()


def open_client(config: LLMConfig, api_key: str) -> AsyncOpenAI:
    """Transport errors (timeouts, 429, 5xx) are retried by the SDK with exponential backoff."""
    return AsyncOpenAI(
        base_url=config.base_url,
        api_key=api_key,
        timeout=REQUEST_TIMEOUT_S,
        max_retries=TRANSPORT_RETRIES,
    )


class OpenAILLMs:
    """LLMs sharing one HTTP client, created on first use, so that runs with nothing left to
    ask need no API key. Close with `aclose()`."""

    def __init__(self, config: LLMConfig, env_file: Path, *, max_concurrency: int = 8):
        self._config = config
        self._env_file = env_file
        self._max_concurrency = max_concurrency
        self._client: AsyncOpenAI | None = None

    def __call__(self, transcript: Transcript) -> "LLM":
        if self._client is None:
            self._client = open_client(self._config, read_api_key(self._env_file))
        return LLM(self._config, self._client, transcript, max_concurrency=self._max_concurrency)

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.close()


class LLM:
    def __init__(
        self,
        config: LLMConfig,
        client: AsyncOpenAI,
        transcript: Transcript,
        *,
        max_concurrency: int = 8,
    ):
        self._config = config
        self._client = client
        self._transcript = transcript
        self._slots = asyncio.Semaphore(max_concurrency)

    async def ask[T: BaseModel](
        self, call_id: str, prompt: Prompt, answer_type: type[T], *, temperature: float
    ) -> T:
        """Answers are logged under `call_id`; asking again with the same id replays the log."""
        if (entry := self._transcript.answered(call_id)) is not None:
            return self._replay(entry, prompt, answer_type)
        async with self._slots:
            outcome = await self._ask_until_valid(call_id, prompt, answer_type, temperature)
        self._log(call_id, prompt, temperature, outcome)
        if outcome.answer is None:
            raise InvalidAnswerError(
                f"{call_id}: no valid answer in {INVALID_ANSWER_RETRIES} attempts ({outcome.error})"
            )
        return answer_type.model_validate(outcome.answer)

    async def _ask_until_valid(
        self, call_id: str, prompt: Prompt, answer_type: type[BaseModel], temperature: float
    ) -> _Outcome:
        usage, error = Usage(), None
        request = self._request(prompt, answer_type, temperature)
        for attempt in range(1, INVALID_ANSWER_RETRIES + 1):
            raw, payload = await self._complete(call_id, request)
            usage += Usage.of_response(payload.get("usage"))
            try:
                return _Outcome(self._extract(raw, payload, answer_type), usage, error=None)
            except _INVALID_ANSWER_ERRORS as invalid:
                error = f"{type(invalid).__name__}: {invalid}"
                logger.warning(
                    "%s: invalid answer, attempt %d/%d: %.200s",
                    call_id,
                    attempt,
                    INVALID_ANSWER_RETRIES,
                    error,
                )
        return _Outcome(None, usage, error)

    async def _complete(self, call_id: str, request: dict) -> tuple[Any, dict[str, Any]]:
        """The raw response and its JSON; waits while the provider is overloaded."""
        for delay in (*BUSY_RETRY_DELAYS_S, None):
            raw = await self._client.chat.completions.with_raw_response.parse(**request)
            payload = raw.http_response.json()
            if not payload.get("error"):
                return raw, payload
            error = ProviderError(payload["error"])
            if not error.busy or delay is None:
                raise error
            logger.warning("%s: %s; retrying in %d s", call_id, error, delay)
            await asyncio.sleep(delay)
        raise AssertionError("unreachable")

    def _request(self, prompt: Prompt, answer_type: type[BaseModel], temperature: float) -> dict:
        response_format = self._response_format(answer_type)
        json_mode = response_format == {"type": "json_object"}
        return {
            "model": self._config.model,
            "messages": [
                {"role": "system", "content": prompt.system},
                {"role": "user", "content": prompt.user + (JSON_MODE_SUFFIX if json_mode else "")},
            ],
            "response_format": response_format,
            "temperature": temperature,
            "max_tokens": self._config.max_tokens,
            "extra_body": self._routing(),
        }

    def _response_format(self, answer_type: type[BaseModel]) -> Any:
        """Strict JSON schema built by the SDK from the type, or plain JSON mode."""
        strict = issubclass(answer_type, StructuredAnswer)
        if strict and self._config.structured_output == "json_schema":
            return answer_type
        return {"type": "json_object"}

    def _routing(self) -> dict[str, Any]:
        """OpenRouter-style extensions understood by routerai."""
        routing: dict[str, Any] = {"reasoning": {"enabled": self._config.reasoning}}
        if self._config.provider:
            routing["provider"] = {
                "order": [self._config.provider],
                "allow_fallbacks": False,
                "require_parameters": True,
            }
        return routing

    @staticmethod
    def _extract(raw: Any, payload: dict[str, Any], answer_type: type[BaseModel]) -> BaseModel:
        if not payload.get("choices"):
            raise EmptyCompletionError("completion without choices")
        message = raw.parse().choices[0].message
        if message.refusal:
            raise RefusalError(message.refusal)
        return message.parsed or answer_type.model_validate_json(message.content or "")

    def _replay[T: BaseModel](
        self, entry: TranscriptEntry, prompt: Prompt, answer_type: type[T]
    ) -> T:
        if not isinstance(entry, LLMEntry) or (entry.system, entry.prompt) != (
            prompt.system,
            prompt.user,
        ):
            raise TranscriptMismatchError(
                f"{entry.call_id}: the logged prompt differs from the current one, so the run's "
                "inputs (artifacts or prompt templates) have changed. Start a new run."
            )
        return answer_type.model_validate(entry.answer)

    def _log(self, call_id: str, prompt: Prompt, temperature: float, outcome: _Outcome) -> None:
        answer = outcome.answer
        self._transcript.append(
            LLMEntry(
                call_id=call_id,
                model=self._config.model,
                system=prompt.system,
                prompt=prompt.user,
                temperature=temperature,
                answer=None if answer is None else answer.model_dump(mode="json", by_alias=True),
                error=outcome.error,
                usage=outcome.usage,
                finished_at=datetime.now(UTC),
            )
        )
