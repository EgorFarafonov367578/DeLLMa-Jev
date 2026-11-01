"""Append-only JSONL log of LLM and Jev calls. Answered calls double as a cache, so runs can
resume and nothing is paid for twice."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Self

from pydantic import BaseModel, JsonValue, TypeAdapter, ValidationError

logger = logging.getLogger(__name__)


class Usage(BaseModel):
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost: float = 0.0

    @classmethod
    def of_response(cls, payload: dict[str, Any] | None) -> Self:
        """Usage reported by an OpenAI-compatible API; routerai/OpenRouter also report `cost`."""
        payload = payload or {}
        return cls(
            calls=1,
            prompt_tokens=payload.get("prompt_tokens") or 0,
            completion_tokens=payload.get("completion_tokens") or 0,
            cost=payload.get("cost") or 0.0,
        )

    def __add__(self, other: "Usage") -> "Usage":
        return Usage(
            calls=self.calls + other.calls,
            prompt_tokens=self.prompt_tokens + other.prompt_tokens,
            completion_tokens=self.completion_tokens + other.completion_tokens,
            cost=self.cost + other.cost,
        )


class _Call(BaseModel):
    call_id: str
    model: str
    answer: JsonValue = None
    error: str | None = None
    usage: Usage
    finished_at: datetime

    @property
    def answered(self) -> bool:
        return self.error is None


class LLMEntry(_Call):
    system: str
    prompt: str
    temperature: float


class JevEntry(_Call):
    state: str
    questions: dict[str, JsonValue]


type TranscriptEntry = LLMEntry | JevEntry
_ENTRY: TypeAdapter[TranscriptEntry] = TypeAdapter(TranscriptEntry)


class Transcript:
    def __init__(self, path: Path):
        self._path = path
        self._answered: dict[str, TranscriptEntry] = {}
        self._usage = Usage()
        for entry in self._read():
            self._remember(entry)

    def answered(self, call_id: str) -> TranscriptEntry | None:
        return self._answered.get(call_id)

    def append(self, entry: TranscriptEntry) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a") as file:
            file.write(entry.model_dump_json() + "\n")
        self._remember(entry)

    def usage(self) -> Usage:
        """Everything spent on this transcript, failed calls included."""
        return self._usage

    def _remember(self, entry: TranscriptEntry) -> None:
        self._usage += entry.usage
        if entry.answered:
            self._answered[entry.call_id] = entry

    def _read(self) -> list[TranscriptEntry]:
        if not self._path.exists():
            return []
        entries = []
        for number, line in enumerate(self._path.read_text().splitlines(), start=1):
            try:
                entries.append(_ENTRY.validate_json(line))
            except ValidationError:
                logger.warning(
                    "%s:%d is not a valid entry (interrupted write?); ignoring it",
                    self._path,
                    number,
                )
        return entries
