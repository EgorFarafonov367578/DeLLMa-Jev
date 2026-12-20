"""Scores a run against the ground truth: accuracy and normalized utility (paper §4, App. B)."""

import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np
from pydantic import BaseModel

from dellma.domain import Domain
from dellma.ground_truth import GroundTruth, build_ground_truth
from dellma.methods import Decision, Method, build_method
from dellma.methods.fixed_utility import FixedUtilityAnalysis
from dellma.problem import DecisionProblem
from dellma.storage import RunDirectory
from dellma.transcript import Usage
from dellma.workspace import Workspace

TIE_TOLERANCE = 1e-9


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
    jev: str | None = None
    finished_problems: int
    total_problems: int
    variants: list[VariantEvaluation]
    diagnostics: dict[str, int]
    usage: Usage | None
    analysis: FixedUtilityAnalysis | None = None
    """Only a run with a fixed utility table has one: how its decisions depend on the forecast."""


def evaluate_run(workspace: Workspace, run: RunDirectory) -> RunEvaluation:
    config = run.load_config()
    method = build_method(config.method)
    problems = {problem.id: problem for problem in Domain(config.domain).problems()}
    records = run.load_records(method.record_type)
    ground_truth = build_ground_truth(config.domain.ground_truth, workspace)
    outcomes = _outcomes_by_variant(method, problems, records, ground_truth)
    return RunEvaluation(
        run=run.name,
        domain=config.domain.name,
        llm=config.llm.name,
        jev=config.jev.name if config.jev else None,
        finished_problems=len(records),
        total_problems=len(problems),
        variants=[_variant(name, results) for name, results in outcomes.items()],
        diagnostics=_total_diagnostics(method.diagnostics(record) for record in records.values()),
        usage=run.transcript.usage() if run.transcript_path.exists() else None,
        analysis=method.analyze(records, problems),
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
            outcomes.setdefault(variant, []).append(outcome(problem, decision, true_utilities))
    return outcomes


def _total_diagnostics(counters: Iterable[Counter[str]]) -> dict[str, int]:
    total: Counter[str] = Counter()
    for counter in counters:
        total.update(counter)  # unlike `+`, keeps zero counts
    return dict(total)


def outcome(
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
