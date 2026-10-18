import asyncio
import re
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, get_args

import pytest
from pydantic import BaseModel

from dellma.answers import DecisionAnswer, FreeformAnswer, RankingAnswer
from dellma.config import ExperimentConfig, ExperimentSpec
from dellma.forecasting import Forecast, Forecaster
from dellma.llm import Prompt
from dellma.workspace import Workspace

PROJECT_ROOT = Path(__file__).parents[1]
FIXTURES = Path(__file__).parent / "fixtures"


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
    overrides: tuple[str, ...] = (),
) -> ExperimentConfig:
    return ExperimentSpec(domain, llm, method, overrides).compose(workspace)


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
    if answer_type is FreeformAnswer:
        return {"weather": "uncertain"}
    fields = {field.alias or name: field for name, field in answer_type.model_fields.items()}
    if "factors" in fields:
        return {name: ["demand"] if name == "factors" else f"about {name}" for name in fields}
    return {
        name: {"low": "likely", "same": "somewhat likely", "high": "unlikely"} for name in fields
    }
