"""Scores a run against the ground truth: accuracy and normalized utility (paper §4, App. B)."""

import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np
from pydantic import BaseModel

from dellma.config import ExperimentConfig, apply_overrides
from dellma.domain import Domain
from dellma.ground_truth import GroundTruth, build_ground_truth
from dellma.methods import Decision, Method, build_method
from dellma.problem import DecisionProblem
from dellma.storage import RunDirectory
from dellma.transcript import Usage
from dellma.workspace import Workspace

TIE_TOLERANCE = 1e-9


class OfflineOverrideError(ValueError):
    pass


class ProblemOutcome(BaseModel):
    problem_id: str
    size: int
    chosen: int
    optimal: int
    utilities: list[float]
    normalized_utility: float

    @property
    def correct(self) -> bool:
        return self.chosen == self.optimal

    @property
    def tied(self) -> bool:
        """Another action has the same utility, so the choice is decided by floating-point noise
        (e.g. with a per-action softmax every expected utility is 1 / samples per action)."""
        best = self.utilities[self.chosen]
        return sum(math.isclose(u, best, rel_tol=TIE_TOLERANCE) for u in self.utilities) > 1


class Metrics(BaseModel):
    problems: int
    accuracy: float
    normalized_utility: float
    ties: int

    @classmethod
    def of(cls, outcomes: Sequence[ProblemOutcome]) -> "Metrics":
        return cls(
            problems=len(outcomes),
            accuracy=float(np.mean([outcome.correct for outcome in outcomes]) * 100),
            normalized_utility=float(np.mean([o.normalized_utility for o in outcomes])),
            ties=sum(outcome.tied for outcome in outcomes),
        )


class VariantEvaluation(BaseModel):
    variant: str
    overall: Metrics
    by_size: dict[int, Metrics]
    outcomes: list[ProblemOutcome]


class RunEvaluation(BaseModel):
    run: str
    domain: str
    llm: str
    finished_problems: int
    total_problems: int
    variants: list[VariantEvaluation]
    diagnostics: dict[str, int]
    usage: Usage | None


def evaluate_run(
    workspace: Workspace, run: RunDirectory, overrides: Sequence[str] = ()
) -> RunEvaluation:
    """`overrides` may only change the aggregation, since the LLM is not asked again."""
    config = _with_offline_overrides(run.load_config(), overrides)
    method = build_method(config.method)
    problems = {problem.id: problem for problem in Domain(config.domain).problems()}
    records = run.load_records(method.record_type)
    ground_truth = build_ground_truth(config.domain.ground_truth, workspace)
    outcomes = _outcomes_by_variant(method, problems, records, ground_truth)
    return RunEvaluation(
        run=run.name,
        domain=config.domain.name,
        llm=config.llm.name,
        finished_problems=len(records),
        total_problems=len(problems),
        variants=[_variant(name, results) for name, results in outcomes.items()],
        diagnostics=_total_diagnostics(method.diagnostics(record) for record in records.values()),
        usage=run.transcript().usage() if run.transcript_path.exists() else None,
    )


def _outcomes_by_variant(
    method: Method[Any, Any],
    problems: Mapping[str, DecisionProblem],
    records: Mapping[str, BaseModel],
    ground_truth: GroundTruth,
) -> dict[str, list[ProblemOutcome]]:
    outcomes: dict[str, list[ProblemOutcome]] = {}
    for problem_id, record in records.items():
        problem = problems[problem_id]
        true_utilities = ground_truth.utilities(problem.products)
        for variant, decision in method.decide(problem, record).items():
            outcomes.setdefault(variant, []).append(_outcome(problem, decision, true_utilities))
    return outcomes


def _with_offline_overrides(config: ExperimentConfig, overrides: Sequence[str]) -> ExperimentConfig:
    if not overrides:
        return config
    if forbidden := [o for o in overrides if not o.startswith("method.aggregations.")]:
        raise OfflineOverrideError(
            f"Only method.aggregations.* can change without asking the LLM again: {forbidden}"
        )
    raw = apply_overrides(config.model_dump(mode="json"), overrides)
    return ExperimentConfig.model_validate(raw)


def _total_diagnostics(counters: Iterable[Counter[str]]) -> dict[str, int]:
    total: Counter[str] = Counter()
    for counter in counters:
        total.update(counter)  # unlike `+`, keeps zero counts
    return dict(total)


def _outcome(
    problem: DecisionProblem, decision: Decision, true_utilities: list[float]
) -> ProblemOutcome:
    best = max(true_utilities)
    return ProblemOutcome(
        problem_id=problem.id,
        size=problem.size,
        chosen=decision.action,
        optimal=true_utilities.index(best),
        utilities=list(decision.utilities),
        normalized_utility=true_utilities[decision.action] / best * 100,
    )


def _variant(name: str, outcomes: Iterable[ProblemOutcome]) -> VariantEvaluation:
    ordered = sorted(outcomes, key=lambda outcome: (outcome.size, outcome.problem_id))
    sizes = sorted({outcome.size for outcome in ordered})
    return VariantEvaluation(
        variant=name,
        overall=Metrics.of(ordered),
        by_size={size: Metrics.of([o for o in ordered if o.size == size]) for size in sizes},
        outcomes=ordered,
    )
