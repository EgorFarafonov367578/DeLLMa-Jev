"""DeLLMa with a fixed utility table: the paper's §3.4 alone, once per state forecast.

The scenarios, actions and rankings of a finished `dellma-uniform` run are the utility table:
nothing is asked again, and the Bradley-Terry fit and the aggregations stay that run's. The
expected utility of every action is then recomputed on the same table for each state forecast,
so only the probabilities of the scenarios change. A scenario weighs what the forecast gives
it, the product of the probabilities of its values; the uniform forecast weighs all of them
equally, so its decisions are the source run's own.

The scenarios were sampled from the uniform forecast, which is why a scenario's weight needs
no correction. It also limits the method: a forecast concentrated on few scenarios (Jev's
usually is) is represented by few of them. `analyze` reports how many, the effective sample
size, together with what swapping the probabilities of one state variable at a time does.
"""

from collections import Counter
from collections.abc import Mapping
from typing import TYPE_CHECKING, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from dellma.beliefs import Marginal, StateBeliefs
from dellma.domain import Domain
from dellma.forecasting import Forecaster
from dellma.llm import AnswerSource
from dellma.methods.base import Decision, Method
from dellma.methods.dellma import (
    DeLLMaConfig,
    DeLLMaRecord,
    UniformForecasting,
    ranking_diagnostics,
)
from dellma.methods.utility import AggregationConfig, expected_utilities, sample_utilities
from dellma.problem import DecisionProblem
from dellma.prompting import PromptBuilder
from dellma.sampling import SamplingPlan
from dellma.workspace import Workspace

if TYPE_CHECKING:
    from dellma.config import ExperimentConfig

type Forecast = Literal["uniform", "llm", "jev"]
"""A state forecast over the LLM's enumerated values, by name (see `Forecaster.beliefs`)."""


class FixedUtilityError(ValueError):
    pass


class FixedUtilityConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["dellma_fixed_utility"] = "dellma_fixed_utility"
    from_run: str
    """A finished `dellma` run of the same domain and LLM that sampled its scenarios from the
    uniform forecast (`dellma-uniform`): its utility table and rule of choice stay fixed."""
    forecasts: list[Forecast] = Field(default=["uniform", "llm", "jev"], min_length=1)
    """The state forecasts whose probabilities step 4 is recomputed with; `jev` is the model
    chosen with --jev."""

    @property
    def uses_jev(self) -> bool:
        return "jev" in self.forecasts


class FixedUtilityRecord(BaseModel):
    source: DeLLMaRecord
    """The source run's samples, minibatches and rankings: the fixed utility table."""
    aggregations: dict[str, AggregationConfig]
    """The source run's step 4: the rule of choice stays its own."""
    marginals: dict[str, dict[str, dict[str, float]]]
    """Per state forecast, the probability of each value of each state variable of the problem."""


class ForecastEffect(BaseModel):
    """How the decisions on one problem depend on the state forecast, the utility table fixed."""

    variables: list[str]
    """The problem's state variables, in the forecast's order."""
    effective_sample_size: dict[str, float]
    """Per forecast, how many scenarios effectively weigh in the decision."""
    single_factor_changes: dict[str, dict[str, list[str]]]
    """Per aggregation and forecast, the state variables whose probabilities alone (the others
    uniform) already change the action, against the uniform forecast."""


class FixedUtilityAnalysis(BaseModel):
    problems: dict[str, ForecastEffect]


class FixedUtility(Method[FixedUtilityRecord, FixedUtilityRecord]):
    record_type = FixedUtilityRecord
    needs_beliefs = True

    def __init__(self, config: FixedUtilityConfig):
        self.config = config
        self.forecasts_uniformly = "uniform" in config.forecasts
        self.forecasts_with_jev = config.uses_jev
        self._source: dict[str, DeLLMaRecord] = {}
        self._aggregations: dict[str, AggregationConfig] = {}
        self._forecasts: dict[str, StateBeliefs] = {}

    async def prepare(
        self, workspace: Workspace, config: "ExperimentConfig", forecaster: Forecaster
    ) -> None:
        # Imported here: storage imports config, which registers the methods.
        from dellma.storage import RunDirectory

        source = RunDirectory(
            workspace.runs_dir / config.domain.name / config.llm.name / self.config.from_run
        )
        if not source.exists():
            raise FixedUtilityError(
                f"There is no run {self.config.from_run!r} of {config.llm.name} on "
                f"{config.domain.name}: the utility table is a finished `dellma-uniform` run"
            )
        source_config = source.load_config()
        source_method = source_config.method
        if not (
            isinstance(source_method, DeLLMaConfig)
            and isinstance(source_method.forecasting, UniformForecasting)
        ):
            raise FixedUtilityError(
                f"{self.config.from_run} samples its scenarios from a forecast other than the "
                "uniform one, so a scenario's weight under another forecast would need a "
                "correction: use a `dellma-uniform` run as the fixed utility table"
            )
        if (source_config.domain, source_config.artifacts_llm) != (
            config.domain,
            config.artifacts_llm,
        ):
            raise FixedUtilityError(
                f"{self.config.from_run} was run on another domain config, or with the forecast "
                f"artifacts of {source_config.artifacts_llm} instead of {config.artifacts_llm}"
            )
        self._source = source.load_records(DeLLMaRecord)
        self._aggregations = source_method.aggregations
        problems = Domain(config.domain).problems()
        if missing := [problem.id for problem in problems if problem.id not in self._source]:
            raise FixedUtilityError(
                f"{self.config.from_run} is not finished: {len(problems) - len(missing)} of "
                f"{len(problems)} problems have a record; run it again to retry the others"
            )
        self._forecasts = {name: await forecaster.beliefs(name) for name in self.config.forecasts}

    def plan(
        self, problem: DecisionProblem, beliefs: StateBeliefs | None, rng: np.random.RandomState
    ) -> FixedUtilityRecord:
        return fixed_record(
            problem,
            self._source[problem.id],
            self._aggregations,
            {name: self._forecasts[name] for name in self.config.forecasts},
            self.config.from_run,
        )

    async def elicit(
        self,
        problem: DecisionProblem,
        plan: FixedUtilityRecord,
        llm: AnswerSource,
        prompts: PromptBuilder,
    ) -> FixedUtilityRecord:
        return plan

    def decide(self, problem: DecisionProblem, record: FixedUtilityRecord) -> dict[str, Decision]:
        return decisions(record, problem.size)[0]

    def analyze(
        self, records: Mapping[str, FixedUtilityRecord], problems: Mapping[str, DecisionProblem]
    ) -> FixedUtilityAnalysis:
        return FixedUtilityAnalysis(
            problems={
                problem_id: decisions(record, problems[problem_id].size)[1]
                for problem_id, record in records.items()
            }
        )

    def planned_calls(self, problem: DecisionProblem) -> int:
        return 0

    def diagnostics(self, record: FixedUtilityRecord) -> Counter[str]:
        return ranking_diagnostics(record.source.plan.batches, record.source.rankings)


def fixed_record(
    problem: DecisionProblem,
    source: DeLLMaRecord,
    aggregations: Mapping[str, AggregationConfig],
    forecasts: Mapping[str, StateBeliefs],
    from_run: str,
) -> FixedUtilityRecord:
    """The source run's table and rule of choice, with each forecast on the problem's variables.
    Every value the source run sampled has to be in every forecast, with some probability left
    to at least one scenario."""
    marginals = {name: _marginals(forecast, problem, name) for name, forecast in forecasts.items()}
    for name, forecast in marginals.items():
        unknown = sorted(
            {
                (variable, sample.state[variable])
                for sample in source.plan.samples
                for variable in problem.state_variables
                if sample.state[variable] not in forecast[variable]
            }
        )
        if unknown:
            variable, value = unknown[0]
            raise FixedUtilityError(
                f"The {name} forecast has no value {value!r} of state variable {variable!r}, "
                f"although {from_run} sampled it ({len(unknown)} such values): the forecasting "
                "artifacts were regenerated after that run"
            )
        if not scenario_weights(source.plan, forecast).any():
            raise FixedUtilityError(
                f"The {name} forecast gives no probability to any scenario that {from_run} "
                f"sampled for {problem.id}"
            )
    return FixedUtilityRecord(source=source, aggregations=dict(aggregations), marginals=marginals)


def decisions(
    record: FixedUtilityRecord, n_actions: int
) -> tuple[dict[str, Decision], ForecastEffect]:
    """The decision of every forecast under every aggregation of the fixed table, and how it
    depends on the forecast."""
    plan = record.source.plan
    actions = np.array([sample.action for sample in plan.samples])
    rankings = [ranking.rank for ranking in record.source.rankings]
    weights = {
        name: scenario_weights(plan, marginals) for name, marginals in record.marginals.items()
    }
    decided: dict[str, Decision] = {}
    changes: dict[str, dict[str, list[str]]] = {}
    for aggregation_name, aggregation in record.aggregations.items():
        utilities = sample_utilities(actions, plan.batches, rankings, aggregation)
        expected = {
            name: expected_utilities(utilities, actions, n_actions, forecast_weights)
            for name, forecast_weights in weights.items()
        }
        for name, per_action in expected.items():
            decided[f"{name}/{aggregation_name}"] = Decision(
                action=int(np.argmax(per_action)), utilities=tuple(per_action)
            )
        uniform_action = int(np.argmax(expected_utilities(utilities, actions, n_actions)))
        for name, marginals in record.marginals.items():
            if name == "uniform":
                continue  # a factor with equal probabilities changes nothing
            for variable, probabilities in marginals.items():
                alone = np.array([probabilities[sample.state[variable]] for sample in plan.samples])
                alone_action = int(
                    np.argmax(expected_utilities(utilities, actions, n_actions, alone))
                )
                if alone_action != uniform_action:
                    changes.setdefault(aggregation_name, {}).setdefault(name, []).append(variable)
    return decided, ForecastEffect(
        variables=list(next(iter(record.marginals.values()))),
        effective_sample_size={
            name: effective_sample_size(forecast_weights, actions)
            for name, forecast_weights in weights.items()
        },
        single_factor_changes=changes,
    )


def scenario_weights(
    plan: SamplingPlan, marginals: Mapping[str, Mapping[str, float]]
) -> np.ndarray:
    """The probability of each sample's scenario under a forecast, the product of the
    probabilities of its values, scaled to a maximum of 1. The uniform forecast thus weighs
    every sample exactly 1, like the plain mean of the source run."""
    weights = np.ones(len(plan.samples))
    for variable, probabilities in marginals.items():
        weights *= [probabilities[sample.state[variable]] for sample in plan.samples]
    return weights / weights.max() if weights.any() else weights


def effective_sample_size(weights: np.ndarray, actions: np.ndarray) -> float:
    """(Sum of weights)^2 / sum of squared weights over an action's samples: 1 when a single
    scenario carries all the weight, the number of samples when they all weigh the same, 0 when
    none does. The median over the actions, which share their scenarios when each state is paired
    with every action."""
    sizes = []
    for action in np.unique(actions):
        selected = weights[actions == action]
        total = selected.sum()
        sizes.append(total**2 / (selected**2).sum() if total > 0 else 0.0)
    return float(np.median(sizes))


def _marginals(
    forecast: StateBeliefs, problem: DecisionProblem, name: str
) -> dict[str, dict[str, float]]:
    marginals = {}
    for variable in problem.state_variables:
        if variable not in forecast.root:
            raise FixedUtilityError(f"The {name} forecast has no state variable {variable!r}")
        marginal = Marginal.from_beliefs(forecast.root[variable])
        marginals[variable] = dict(zip(marginal.values, marginal.probabilities, strict=True))
    return marginals
