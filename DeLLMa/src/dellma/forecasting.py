"""Steps 1-2 of DeLLMa, done once per (domain, LLM) and stored in artifacts/<domain>/<llm>/:
the LLM's summary of the report (agriculture context) and its forecast of the state variables.
"""

import logging
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from dellma.answers import report_summary_answer, state_beliefs_answer
from dellma.beliefs import StateBeliefs
from dellma.context import ContextSource, ReportSummary, UsdaReportConfig, build_context_source
from dellma.domain import Domain, DomainConfig
from dellma.jev import Jev
from dellma.llm import AnswerSource, InvalidAnswerError, LLMFactory, Prompt
from dellma.prompting import PromptBuilder, report_summary_prompt
from dellma.realized import DEFAULT_STABLE_BAND, RealizedState
from dellma.transcript import Transcript
from dellma.workspace import Workspace

FORECAST_TEMPERATURES = (0.0, 0.3)
"""A malformed greedy forecast is asked again with a little noise, as in the authors' setup."""

logger = logging.getLogger(__name__)


class MissingArtifactError(FileNotFoundError):
    pass


class ForecastControl(BaseModel):
    """A control for what the Jev forecast does: its probabilities stay on every state variable,
    as sharp as Jev's, but go to the values in another order."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["oracle", "shuffled"]
    draw: int = Field(1, ge=1)
    """Which shuffled order, the seed of the draw; the oracle does not use it."""

    @property
    def name(self) -> str:
        return "oracle" if self.kind == "oracle" else f"shuffled-{self.draw}"


def oracle_beliefs(
    probabilities: StateBeliefs, realized: RealizedState, stable_band: float = DEFAULT_STABLE_BAND
) -> StateBeliefs:
    """Jev's probabilities, but in every observed state variable the value that was realized
    and Jev's most likely value exchange probabilities. A variable whose outcome is not
    observed, or that no value of its grid stands for, keeps Jev's probabilities. As sharp as
    Jev's on every variable and right where the outcome is known: an upper bound for a state
    forecast."""
    reordered = {}
    for variable, values in probabilities.root.items():
        target = realized.value(variable, list(values), stable_band)
        if target is None:
            if realized.changes[variable] is not None:
                logger.warning(
                    "the oracle keeps Jev's probabilities of %s: its outcome %s is on no value "
                    "of the forecast's grid",
                    variable,
                    realized.label(variable),
                )
            reordered[variable] = dict(values)
            continue
        favorite = max(values, key=values.get)
        reordered[variable] = dict(values)
        reordered[variable][target], reordered[variable][favorite] = (
            values[favorite],
            values[target],
        )
    return StateBeliefs(reordered)


def shuffled_beliefs(probabilities: StateBeliefs, draw: int) -> StateBeliefs:
    """Jev's probabilities shuffled over the values of every state variable. As sharp as Jev's
    and knowing nothing: what the sharpness of a forecast does on its own."""
    rng = np.random.default_rng(draw)
    return StateBeliefs(
        {
            variable: dict(zip(values, rng.permutation(list(values.values())), strict=True))
            for variable, values in probabilities.root.items()
        }
    )


@dataclass(frozen=True)
class Forecast:
    context: ContextSource
    beliefs: StateBeliefs | None


class ArtifactStore:
    def __init__(self, directory: Path):
        self.directory = directory

    @classmethod
    def of(cls, workspace: Workspace, domain: str, llm: str) -> "ArtifactStore":
        return cls(workspace.artifacts_dir(domain, llm))

    @property
    def summary_path(self) -> Path:
        return self.directory / "report_summary.json"

    @property
    def beliefs_path(self) -> Path:
        return self.directory / "state_beliefs.json"

    def jev_beliefs_path(self, jev: str) -> Path:
        """The probabilities given by a Jev preset, e.g. state_beliefs.jev-1.13.json."""
        return self.directory / f"state_beliefs.{jev}.json"

    @property
    def uniform_beliefs_path(self) -> Path:
        """Equal probabilities over the values the LLM enumerated."""
        return self.directory / "state_beliefs.uniform.json"

    def transcript(self) -> Transcript:
        return Transcript(self.directory / "transcript.jsonl")

    def load_summary(self) -> ReportSummary | None:
        return _load(self.summary_path, ReportSummary)

    def load_beliefs(self, path: Path | None = None) -> StateBeliefs | None:
        return _load(path or self.beliefs_path, StateBeliefs)

    def save(self, path: Path, artifact: BaseModel) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        path.write_text(artifact.model_dump_json(indent=4))


class Forecaster:
    """Loads the artifacts of `llm` and asks it only for the missing ones. Without `llms`
    nothing is generated (e.g. when an experiment borrows the forecast of another LLM).
    With `jevs`, the probabilities of the forecast's values come from Jev."""

    def __init__(
        self,
        workspace: Workspace,
        domain: DomainConfig,
        llm: str,
        llms: LLMFactory | None = None,
        jevs: Callable[[Transcript], Jev] | None = None,
    ):
        self._workspace = workspace
        self._domain = Domain(domain)
        self._llm_name = llm
        self._store = ArtifactStore.of(workspace, domain.name, llm)
        self._llms = llms
        self._llm: AnswerSource | None = None
        self._jevs = jevs

    def missing(
        self,
        *,
        with_beliefs: bool,
        jev: str | None = None,
        uniform: bool = False,
        control: ForecastControl | None = None,
    ) -> list[Path]:
        needed = [self._store.summary_path] if self._needs_summary else []
        if with_beliefs:
            needed.append(self._store.beliefs_path)
        if with_beliefs and jev:
            needed.append(self._store.jev_beliefs_path(jev))
        if with_beliefs and jev and control:
            needed.append(self._store.jev_beliefs_path(f"{jev}.{control.name}"))
        if with_beliefs and uniform:
            needed.append(self._store.uniform_beliefs_path)
        return [path for path in needed if not path.exists()]

    async def forecast(
        self,
        *,
        with_beliefs: bool,
        uniform: bool = False,
        control: ForecastControl | None = None,
    ) -> Forecast:
        context = await self._context()
        beliefs = None
        if with_beliefs:
            enumerated = self._store.load_beliefs() or await self._generate_beliefs(context)
            beliefs = await self._uniform_beliefs(enumerated) if uniform else enumerated
        if beliefs is not None and self._jevs is not None:
            jev = self._jevs(self._transcript)
            beliefs = await self._jev_beliefs(jev, context, beliefs, control)
        return Forecast(context, beliefs)

    async def beliefs(self, name: str) -> StateBeliefs:
        """One forecast over the LLM's enumerated values, by name: `llm`, `uniform` or `jev`
        (which needs `jevs`). Like `forecast`, it generates what is missing."""
        context = await self._context()
        enumerated = self._store.load_beliefs() or await self._generate_beliefs(context)
        match name:
            case "llm":
                return enumerated
            case "uniform":
                return await self._uniform_beliefs(enumerated)
            case "jev":
                if self._jevs is None:
                    raise ValueError("The Jev forecast needs a Jev preset (--jev)")
                return await self._jev_beliefs(self._jevs(self._transcript), context, enumerated)
        raise ValueError(f"Unknown state forecast {name!r}")

    async def _uniform_beliefs(self, enumerated: StateBeliefs) -> StateBeliefs:
        path = self._store.uniform_beliefs_path
        if cached := self._store.load_beliefs(path):
            return cached
        uniform = StateBeliefs(
            {
                variable: {value: 1.0 / len(values) for value in values}
                for variable, values in enumerated.root.items()
            }
        )
        self._store.save(path, uniform)
        return uniform

    @property
    def _needs_summary(self) -> bool:
        return isinstance(self._domain.config.context, UsdaReportConfig)

    @property
    def _stable_band(self) -> float:
        band = self._domain.config.stable_band
        return DEFAULT_STABLE_BAND if band is None else band

    async def _context(self) -> ContextSource:
        summary = None
        if self._needs_summary:
            summary = self._store.load_summary() or await self._generate_summary()
        domain = self._domain.config
        return build_context_source(
            domain.context, self._workspace, budget=domain.budget, unit=domain.unit, summary=summary
        )

    async def _generate_summary(self) -> ReportSummary:
        report = self._workspace.resolve(self._domain.config.context.report).read_text()
        answer = await self._require_llm().ask(
            "report-summary",
            report_summary_prompt(self._domain, report),
            report_summary_answer(self._domain.products),
            temperature=0.0,
        )
        fields = answer.model_dump(by_alias=True)
        summary = ReportSummary(
            summary=fields.pop("summary"), factors=fields.pop("factors"), products=fields
        )
        self._store.save(self._store.summary_path, summary)
        return summary

    async def _generate_beliefs(self, context: ContextSource) -> StateBeliefs:
        problem = self._domain.full_problem()
        variables = list(problem.state_variables)
        fixed = self._domain.fixed_values(problem.products)
        fixed = {variable: fixed[variable] for variable in variables if variable in fixed}
        prompt = PromptBuilder(self._domain, context).belief_elicitation(fixed)
        answer_type = state_beliefs_answer(
            variables, self._domain.config.values_per_state_variable, fixed
        )
        answer = await self._ask_with_rising_temperature(prompt, answer_type)
        beliefs = StateBeliefs(answer.model_dump(by_alias=True))
        self._store.save(self._store.beliefs_path, beliefs)
        return beliefs

    async def _jev_beliefs(
        self,
        jev: Jev,
        context: ContextSource,
        beliefs: StateBeliefs,
        control: ForecastControl | None = None,
    ) -> StateBeliefs:
        probabilities = self._store.load_beliefs(self._store.jev_beliefs_path(jev.config.name))
        if probabilities is None:
            problem = self._domain.full_problem()
            probabilities = await jev.state_probabilities(
                f"state-probabilities/{jev.config.name}",
                context.render(problem.products),
                problem.state_variables,
                beliefs,
            )
            self._store.save(self._store.jev_beliefs_path(jev.config.name), probabilities)
        if control is None:
            return probabilities
        path = self._store.jev_beliefs_path(f"{jev.config.name}.{control.name}")
        if (reordered := self._store.load_beliefs(path)) is None:
            reordered = (
                oracle_beliefs(
                    probabilities,
                    RealizedState.load(
                        self._workspace, self._domain.config, list(probabilities.root)
                    ),
                    stable_band=self._stable_band,
                )
                if control.kind == "oracle"
                else shuffled_beliefs(probabilities, control.draw)
            )
            self._store.save(path, reordered)
        return reordered

    async def _ask_with_rising_temperature(
        self, prompt: Prompt, answer_type: type[BaseModel]
    ) -> BaseModel:
        llm = self._require_llm()
        *first_temperatures, last_temperature = FORECAST_TEMPERATURES
        for attempt, temperature in enumerate(first_temperatures):
            with suppress(InvalidAnswerError):
                return await llm.ask(
                    f"state-beliefs-{attempt}", prompt, answer_type, temperature=temperature
                )
        call_id = f"state-beliefs-{len(first_temperatures)}"
        return await llm.ask(call_id, prompt, answer_type, temperature=last_temperature)

    def _require_llm(self) -> AnswerSource:
        if self._llms is None:
            raise MissingArtifactError(
                f"Forecasting artifacts are missing in {self._store.directory}. They are only "
                f"generated by their own LLM: dellma forecast --llm {self._llm_name}"
            )
        if self._llm is None:
            self._llm = self._llms(self._transcript)
        return self._llm

    @cached_property
    def _transcript(self) -> Transcript:
        """Shared by the LLM and Jev, so each sees the other's calls."""
        return self._store.transcript()


def _load[A: BaseModel](path: Path, artifact_type: type[A]) -> A | None:
    return artifact_type.model_validate_json(path.read_text()) if path.exists() else None
