"""Runs an experiment: plan every problem, ask the LLM about the unfinished ones, store records."""

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from openai import APIError
from typesafe_sdk import TypeSafeError

from dellma.beliefs import StateBeliefs
from dellma.config import ExperimentConfig
from dellma.domain import Domain
from dellma.forecasting import Forecaster
from dellma.jev import Jev, JevFactory
from dellma.llm import AnswerSource, InvalidAnswerError, LLMFactory, ProviderError
from dellma.methods import build_method
from dellma.problem import DecisionProblem, ProblemSelection
from dellma.prompting import PromptBuilder
from dellma.storage import RunDirectory
from dellma.transcript import Transcript
from dellma.workspace import Workspace

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RunPreview:
    pending: list[DecisionProblem]
    finished: int
    llm_calls: int
    missing_artifacts: list[Path]


@dataclass(frozen=True)
class RunResult:
    elicited: int
    failed: list[str]


class ExperimentRunner:
    def __init__(
        self,
        workspace: Workspace,
        config: ExperimentConfig,
        run: RunDirectory,
        selection: ProblemSelection = ProblemSelection(),
        jevs: JevFactory | None = None,
    ):
        self._workspace = workspace
        self._config = config
        self._run = run
        self._selection = selection
        self._domain = Domain(config.domain)
        self._jevs = jevs or partial(Jev, env_file=workspace.env_file)
        jev = self._jevs(config.jev, run.transcript) if config.jev else None
        self._method = build_method(config.method, jev)

    @property
    def config(self) -> ExperimentConfig:
        return self._config

    @property
    def run_directory(self) -> RunDirectory:
        return self._run

    def preview(self) -> RunPreview:
        selected = self._selection.apply(self._domain.problems())
        pending = [problem for problem in selected if not self._run.has_record(problem.id)]
        forecaster = self._forecaster(llms=None)
        return RunPreview(
            pending=pending,
            finished=len(selected) - len(pending),
            llm_calls=sum(self._method.planned_calls(problem) for problem in pending),
            missing_artifacts=forecaster.missing(
                with_beliefs=self._method.needs_beliefs,
                jev=self._forecasting_jev_name,
                uniform=self._method.forecasts_uniformly,
                control=self._method.forecast_control,
            ),
        )

    async def run(
        self, llms: LLMFactory, on_problem_done: Callable[[], None] = lambda: None
    ) -> RunResult:
        self._run.bind(self._config)
        pending = self.preview().pending
        if not pending:
            return RunResult(elicited=0, failed=[])
        forecaster = self._forecaster(llms, self._forecasting_jevs())
        await self._method.prepare(self._workspace, self._config, forecaster)
        forecast = await forecaster.forecast(
            with_beliefs=self._method.needs_beliefs,
            uniform=self._method.forecasts_uniformly,
            control=self._method.forecast_control,
        )
        prompts = PromptBuilder(self._domain, forecast.context, forecast.beliefs)
        plans = self._plan_all_problems(forecast.beliefs)
        llm = llms(self._run.transcript)
        succeeded = await asyncio.gather(
            *(
                self._elicit(problem, plans[problem.id], llm, prompts, on_problem_done)
                for problem in pending
            )
        )
        failed = [problem.id for problem, ok in zip(pending, succeeded, strict=True) if not ok]
        return RunResult(elicited=len(pending) - len(failed), failed=failed)

    def _forecaster(
        self, llms: LLMFactory | None, jevs: Callable[[Transcript], Jev] | None = None
    ) -> Forecaster:
        """Artifacts borrowed from another LLM are only read, never generated."""
        config = self._config
        own_llms = None if config.artifacts_from else llms
        return Forecaster(self._workspace, config.domain, config.artifacts_llm, own_llms, jevs)

    @property
    def _forecasting_jev_name(self) -> str | None:
        jev = self._config.jev
        return jev.name if jev and self._method.forecasts_with_jev else None

    def _forecasting_jevs(self) -> Callable[[Transcript], Jev] | None:
        jev = self._config.jev
        return partial(self._jevs, jev) if jev and self._method.forecasts_with_jev else None

    def _plan_all_problems(self, beliefs: StateBeliefs | None) -> dict[str, Any]:
        """Plans every problem of the domain in canonical order, whatever the selection, so that
        a problem always gets the same samples (and the authors' code gets reproduced)."""
        rng = np.random.RandomState(self._config.seed)
        return {
            problem.id: self._method.plan(problem, beliefs, rng)
            for problem in self._domain.problems()
        }

    async def _elicit(
        self,
        problem: DecisionProblem,
        plan: Any,
        llm: AnswerSource,
        prompts: PromptBuilder,
        on_done: Callable[[], None],
    ) -> bool:
        try:
            record = await self._method.elicit(problem, plan, llm, prompts)
        except (InvalidAnswerError, ProviderError, APIError, TypeSafeError) as error:
            logger.error("%s left unfinished: %s", problem.id, error)
            return False
        finally:
            on_done()
        self._run.save_record(problem.id, record)
        return True
