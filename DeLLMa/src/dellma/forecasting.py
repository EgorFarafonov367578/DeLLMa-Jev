"""Steps 1-2 of DeLLMa, done once per (domain, LLM) and stored in artifacts/<domain>/<llm>/:
the LLM's summary of the report (agriculture context) and its forecast of the state variables.
"""

from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from pydantic import BaseModel

from dellma.answers import report_summary_answer, state_beliefs_answer
from dellma.beliefs import StateBeliefs
from dellma.context import ContextSource, ReportSummary, UsdaReportConfig, build_context_source
from dellma.domain import Domain, DomainConfig
from dellma.jev import Jev
from dellma.llm import AnswerSource, InvalidAnswerError, LLMFactory, Prompt
from dellma.prompting import PromptBuilder, report_summary_prompt
from dellma.transcript import Transcript
from dellma.workspace import Workspace

FORECAST_TEMPERATURES = (0.0, 0.3)
"""A malformed greedy forecast is asked again with a little noise, as in the authors' setup."""


class MissingArtifactError(FileNotFoundError):
    pass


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

    def missing(self, *, with_beliefs: bool, jev: str | None = None, uniform: bool = False) -> list[Path]:
        needed = [self._store.summary_path] if self._needs_summary else []
        if with_beliefs:
            needed.append(self._store.beliefs_path)
        if with_beliefs and jev:
            needed.append(self._store.jev_beliefs_path(jev))
        if with_beliefs and uniform:
            needed.append(self._store.uniform_beliefs_path)
        return [path for path in needed if not path.exists()]

    async def forecast(self, *, with_beliefs: bool, uniform: bool = False) -> Forecast:
        context = await self._context()
        beliefs = None
        if with_beliefs:
            enumerated = self._store.load_beliefs() or await self._generate_beliefs(context)
            beliefs = await self._uniform_beliefs(enumerated) if uniform else enumerated
        if beliefs is not None and self._jevs is not None:
            beliefs = await self._jev_beliefs(self._jevs(self._transcript), context, beliefs)
        return Forecast(context, beliefs)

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
        prompt = PromptBuilder(self._domain, context).belief_elicitation()
        variables = list(self._domain.full_problem().state_variables)
        answer_type = state_beliefs_answer(variables, self._domain.config.values_per_state_variable)
        answer = await self._ask_with_rising_temperature(prompt, answer_type)
        beliefs = StateBeliefs(answer.model_dump(by_alias=True))
        self._store.save(self._store.beliefs_path, beliefs)
        return beliefs

    async def _jev_beliefs(
        self, jev: Jev, context: ContextSource, beliefs: StateBeliefs
    ) -> StateBeliefs:
        path = self._store.jev_beliefs_path(jev.config.name)
        if cached := self._store.load_beliefs(path):
            return cached
        problem = self._domain.full_problem()
        probabilities = await jev.state_probabilities(
            f"state-probabilities/{jev.config.name}",
            context.render(problem.products),
            problem.state_variables,
            beliefs,
        )
        self._store.save(path, probabilities)
        return probabilities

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
