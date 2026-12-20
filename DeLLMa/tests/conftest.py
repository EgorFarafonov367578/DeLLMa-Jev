import asyncio
import json
import re
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, get_args

import httpx2
import pytest
from pydantic import BaseModel

from dellma.answers import DecisionAnswer, FreeformAnswer, RankingAnswer, UnknownFactorsAnswer
from dellma.config import ExperimentConfig, ExperimentSpec
from dellma.forecasting import Forecast, Forecaster
from dellma.jev import Jev, JevConfig
from dellma.llm import Prompt
from dellma.transcript import Transcript
from dellma.workspace import Workspace

PROJECT_ROOT = Path(__file__).parents[1]
FIXTURES = Path(__file__).parent / "fixtures"
TEST_JEV = JevConfig(name="jev-test", model="typesafe/jev-test")


@pytest.fixture(scope="session")
def workspace() -> Workspace:
    return Workspace(PROJECT_ROOT)


@pytest.fixture(scope="session")
def workspace_factory() -> Callable[..., Workspace]:
    """A workspace in `root` that shares (symlinks) some folders of the project."""

    def create(root: Path, shared: Iterable[str] = ("configs", "data", "artifacts")) -> Workspace:
        for folder in shared:
            (root / folder).symlink_to(PROJECT_ROOT / folder)
        return Workspace(root)

    return create


@pytest.fixture
def scratch(tmp_path, workspace_factory) -> Workspace:
    return workspace_factory(tmp_path)


def compose(
    workspace: Workspace,
    domain: str = "agriculture-2021",
    llm: str = "qwen3.7-flash",
    method: str = "zero-shot",
) -> ExperimentConfig:
    return ExperimentSpec(domain, llm, method).compose(workspace)


def load_forecast(workspace: Workspace, config: ExperimentConfig) -> Forecast:
    forecaster = Forecaster(workspace, config.domain, config.artifacts_llm)
    return asyncio.run(forecaster.forecast(with_beliefs=True))


class FakeLLM:
    """Answers every prompt with `respond` (default: `plausible_answer`) and records the calls."""

    def __init__(self, respond: Callable[[str, Prompt, type[BaseModel]], Any] | None = None):
        self._respond = respond or plausible_answer
        self.calls: list[str] = []

    async def ask(self, call_id: str, prompt: Prompt, answer_type, *, temperature: float):
        self.calls.append(call_id)
        return answer_type.model_validate(self._respond(call_id, prompt, answer_type))

    def factory(self, transcript=None) -> "FakeLLM":
        return self


def plausible_answer(call_id: str, prompt: Prompt, answer_type: type[BaseModel]) -> Any:
    """A valid answer of any type DeLLMa asks for: first action, ranking in prompt order, ..."""
    if issubclass(answer_type, DecisionAnswer):
        first_label = get_args(answer_type.model_fields["decision"].annotation)[0]
        return {"decision": first_label, "explanation": "fake"}
    if answer_type is RankingAnswer:
        pairs = len(re.findall(r"^- State-Action Pair \d+\.", prompt.user, re.MULTILINE))
        return {
            "decision": "State-Action Pair 1",
            "rank": list(range(1, pairs + 1)),
            "explanation": "fake",
        }
    if answer_type is UnknownFactorsAnswer:
        return {"unknown_factors": [{"factor": "weather", "description": "uncertain"}]}
    if answer_type is FreeformAnswer:
        return {"weather": "uncertain"}
    fields = {field.alias or name: field for name, field in answer_type.model_fields.items()}
    if "factors" in fields:
        return {name: ["demand"] if name == "factors" else f"about {name}" for name in fields}
    beliefs = {"low": "likely", "same": "somewhat likely", "high": "unlikely"}
    # a domain that fixes the values of some state variables lists them in the prompt
    given = {}
    if "The values of the following state variables are given" in prompt.user:
        listed = prompt.user.split("The values of the following state variables are given")[-1]
        given = {
            variable: [value.strip() for value in values.split(";")]
            for variable, values in re.findall(r"^- (.+?): (.+)$", listed, re.MULTILINE)
        }
    return {
        name: dict(zip(given[name], beliefs.values(), strict=True))
        if name in given
        else dict(beliefs)
        for name in fields
    }


class FakeJevServer:
    """routerai's decisions API: a choice is certain of its first option; a score is the number
    of the action the question mentions ("... Action 2. avocado ..." scores 2)."""

    def __init__(self):
        self.requests: list[dict[str, Any]] = []

    def client(self, config: JevConfig, transcript: Transcript) -> Jev:
        return Jev(config, transcript, Path("missing.env"), httpx2.MockTransport(self.handle))

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        assert str(request.url) == "https://routerai.ru/api/v1/systemone"
        body = json.loads(request.content)
        self.requests.append(body)
        answers = {name: _fake_answer(question) for name, question in body["questions"].items()}
        usage = {"input_tokens": 1, "output_tokens": 0}
        return httpx2.Response(
            200, json={"model": body["model"], "answers": answers, "usage": usage}
        )


class SoftJevServer:
    """routerai's decisions API giving the three options of a choice 60/30/10%, in order."""

    def __init__(self):
        self.requests: list[dict[str, Any]] = []

    def client(self, config: JevConfig, transcript: Transcript) -> Jev:
        return Jev(config, transcript, Path("missing.env"), httpx2.MockTransport(self.handle))

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        answers = {
            name: {
                "type": "choice",
                "choice": next(iter(question["criteria"])),
                "confidence": 0.6,
                "probabilities": dict(zip(question["criteria"], (0.6, 0.3, 0.1), strict=True)),
            }
            for name, question in body["questions"].items()
        }
        return httpx2.Response(
            200,
            json={
                "model": body["model"],
                "answers": answers,
                "usage": {"input_tokens": 1, "output_tokens": 0},
            },
        )


def _fake_answer(question: dict[str, Any]) -> dict[str, Any]:
    options = list(question["criteria"])
    if question["type"] == "choice":
        probabilities = {option: float(index == 0) for index, option in enumerate(options)}
        return {
            "type": "choice",
            "choice": options[0],
            "confidence": 1.0,
            "probabilities": probabilities,
        }
    action = int(re.search(r"Action (\d+)\.", question["instructions"])[1])
    return {
        "type": "score",
        "score": float(action),
        "confidence": 1.0,
        "legend": dict(enumerate(options)),
        "probabilities": {index: 1.0 / len(options) for index in range(len(options))},
    }
