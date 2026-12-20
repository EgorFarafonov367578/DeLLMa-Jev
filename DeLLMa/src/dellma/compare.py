"""Runs compared on the problems they share: by how much one decides better than another, with
a confidence interval and an exact test, and where a difference comes from — the seed, one
product of the domain, or half of a run's rankings."""

import json
import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from dellma.domain import Domain, DomainConfig
from dellma.evaluation import ProblemOutcome, RunEvaluation
from dellma.methods.dellma import DeLLMaConfig, DeLLMaRecord
from dellma.methods.utility import AggregationConfig, decide_by_expected_utility
from dellma.report import MISSING, TableData, variant_name
from dellma.storage import RunDirectory

BOOTSTRAP_SAMPLES = 20_000
"""Resamples of the problems behind one confidence interval."""
BOOTSTRAP_SEED = 0
HALVES = 5
"""Random splits of a run's rankings that its stability is averaged over."""
HALVES_SEED = 0
DIFFERENCE = ("Difference [95% CI], pp", "p", "p (Holm)", "Only A / only B right", "Same action")
"""The columns a comparison adds beyond its two runs."""
TESTED = DIFFERENCE[:3]
"""The same, without what tells the two runs' decisions apart."""


class ComparisonError(ValueError):
    pass


@dataclass(frozen=True)
class Decisions:
    """One variant of one run: what it chose on every problem it finished."""

    name: str
    outcomes: Mapping[str, ProblemOutcome]


@dataclass(frozen=True)
class Comparison:
    """Run A against run B on the problems both finished, for one variant."""

    a: str
    b: str
    problems: int
    accuracy_a: float
    accuracy_b: float
    difference: float
    """Accuracy of A minus that of B, in percentage points."""
    interval: tuple[float, float]
    """Bootstrap confidence interval of the difference."""
    p_value: float
    """Two-sided exact McNemar test of the difference."""
    only_a: int
    """Problems only A got right."""
    only_b: int
    same_action: float
    """Share of the problems in which both chose the same action, in percent."""


def compare(decisions_a: Decisions, decisions_b: Decisions) -> Comparison:
    """A against B on the problems both finished."""
    problem_ids = sorted(decisions_a.outcomes.keys() & decisions_b.outcomes.keys())
    if not problem_ids:
        raise ComparisonError(f"{decisions_a.name} and {decisions_b.name} share no problem")
    right_a = [int(decisions_a.outcomes[i].correct) for i in problem_ids]
    right_b = [int(decisions_b.outcomes[i].correct) for i in problem_ids]
    only_a = sum(x and not y for x, y in zip(right_a, right_b, strict=True))
    only_b = sum(y and not x for x, y in zip(right_a, right_b, strict=True))
    return Comparison(
        a=decisions_a.name,
        b=decisions_b.name,
        problems=len(problem_ids),
        accuracy_a=100 * sum(right_a) / len(problem_ids),
        accuracy_b=100 * sum(right_b) / len(problem_ids),
        difference=100 * (sum(right_a) - sum(right_b)) / len(problem_ids),
        interval=_interval([x - y for x, y in zip(right_a, right_b, strict=True)]),
        p_value=mcnemar_exact(only_a, only_b),
        only_a=only_a,
        only_b=only_b,
        same_action=100
        * sum(decisions_a.outcomes[i].chosen == decisions_b.outcomes[i].chosen for i in problem_ids)
        / len(problem_ids),
    )


def mcnemar_exact(only_a: int, only_b: int) -> float:
    """Two-sided exact McNemar test: are the problems only one of two runs got right split
    evenly? A two-sided sign test, i.e. the binomial distribution with probability 1/2."""
    n = only_a + only_b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(only_a, only_b) + 1)) / 2**n
    return min(1.0, 2 * tail)


def random_choice_p_value(sizes: Sequence[int], hits: int) -> float:
    """Probability that choosing an action uniformly at random on problems with these numbers
    of actions gets at least `hits` right: the upper tail of the Poisson-binomial distribution
    of the number of right choices."""
    distribution = [1.0]
    for size in sizes:
        right, nxt = 1 / size, [0.0] * (len(distribution) + 1)
        for number, mass in enumerate(distribution):
            nxt[number] += mass * (1 - right)
            nxt[number + 1] += mass * right
        distribution = nxt
    return min(1.0, sum(distribution[hits:]))


def holm(p_values: Sequence[float]) -> list[float]:
    """Each p-value corrected so that the family keeps a 5% significance level together
    (Holm's step-down method)."""
    order = sorted(range(len(p_values)), key=lambda i: p_values[i])
    adjusted = [0.0] * len(p_values)
    largest = 0.0
    for rank, index in enumerate(order):
        largest = max(largest, min(1.0, (len(p_values) - rank) * p_values[index]))
        adjusted[index] = largest
    return adjusted


def shared_variants(evaluations: Sequence[RunEvaluation], variant: str | None = None) -> list[str]:
    """The variants to compare: `variant`, or else those every run has. A run with a single
    variant (zero-shot, CoT) stands in for any."""
    if variant is not None:
        for evaluation in evaluations:
            _variant_of(evaluation, variant)
        return [variant]
    shared: set[str] | None = None
    for evaluation in evaluations:
        names = {v.variant for v in evaluation.variants}
        if len(names) > 1:
            shared = names if shared is None else shared & names
    if shared is None:
        shared = {v.variant for v in evaluations[0].variants}
    if not shared:
        raise ComparisonError("the runs share no variant; choose one with --variant")
    return sorted(shared)


def decisions_of(evaluation: RunEvaluation, variant: str) -> Decisions:
    name = _variant_of(evaluation, variant)
    return Decisions(
        variant_name(evaluation, name),
        {
            outcome.problem_id: outcome
            for v in evaluation.variants
            if v.variant == name
            for outcome in v.outcomes
        },
    )


def comparison_tables(
    evaluations: Sequence[RunEvaluation],
    reference: int | None = None,
    variant: str | None = None,
) -> list[TableData]:
    """Per shared variant: the runs' accuracy on the problems every run finished, and the
    pairs' differences — each run against run number `reference` if given, else every pair."""
    tables = []
    for name in shared_variants(evaluations, variant):
        decisions = [decisions_of(evaluation, name) for evaluation in evaluations]
        common = sorted(set.intersection(*(set(d.outcomes) for d in decisions)))
        if not common:
            raise ComparisonError(f"no problem is finished in every run ({name})")
        tables.append(_accuracy_table(name, decisions, common))
        tables.append(_difference_table(name, _pairs(decisions, reference)))
    return tables


def product_ids_by_problem(domain: DomainConfig) -> dict[str, list[str]]:
    """Of every problem of the domain: the ids of its products, by problem id."""
    return {
        problem.id: [product.id for product in problem.products]
        for problem in Domain(domain).problems()
    }


def split_tables(
    evaluations: Sequence[RunEvaluation],
    products_of: Mapping[str, Sequence[str]],
    product: str,
    reference: int | None = None,
    variant: str | None = None,
) -> list[TableData]:
    """The same, on the problems that contain `product` and on those that do not: a difference
    that lives in one of the two is a difference about that product."""
    known = sorted({p for products in products_of.values() for p in products})
    if product not in known:
        raise ComparisonError(f"{product!r} is not a product of the domain: {', '.join(known)}")
    with_product = {i for i, products in products_of.items() if product in products}
    parts = (f"with {product}", f"without {product}")
    tables = []
    for name in shared_variants(evaluations, variant):
        decisions = [decisions_of(evaluation, name) for evaluation in evaluations]
        common = sorted(set.intersection(*(set(d.outcomes) for d in decisions)))
        subsets = (
            [i for i in common if i in with_product],
            [i for i in common if i not in with_product],
        )
        rows = [[d.name, *(_subset(d.outcomes, ids) for ids in subsets)] for d in decisions]
        tables.append((f"{name}: accuracy with {product} and without", ["Run", *parts], rows))
        pairs = _pairs(decisions, reference)
        compared = [
            [compare(_on(a, ids), _on(b, ids)) for a, b in pairs] if ids else [] for ids in subsets
        ]
        adjusted = [holm([c.p_value for c in comparisons]) for comparisons in compared]
        rows = []
        for i, (a, b) in enumerate(pairs):
            cells = [
                cell
                for s, ids in enumerate(subsets)
                for cell in (
                    _difference_cells(compared[s][i], adjusted[s][i], tested_only=True)
                    if ids
                    else [MISSING] * len(TESTED)
                )
            ]
            rows.append([a.name, b.name, *cells])
        tables.append(
            (
                f"{name}: paired differences with {product} and without, A - B",
                ["A", "B", *(f"{part}: {column}" for part in parts for column in TESTED)],
                rows,
            )
        )
    return tables


def _subset(outcomes: Mapping[str, ProblemOutcome], problem_ids: Sequence[str]) -> str:
    """`accuracy (problems)`; a dash when no problem is in the subset."""
    if not problem_ids:
        return MISSING
    return f"{_percent(_accuracy(outcomes, problem_ids))} ({len(problem_ids)})"


def seed_tables(
    runs: Sequence[RunDirectory], evaluations: Sequence[RunEvaluation], variant: str | None = None
) -> list[TableData]:
    """Runs whose configs differ by the seed only: how far apart their accuracies are."""
    groups: dict[str, list[int]] = {}
    for position, run in enumerate(runs):
        groups.setdefault(without_seed(run.load_config()), []).append(position)
    tables = []
    for members in groups.values():
        if len(members) < 2:
            continue
        members.sort(key=lambda position: runs[position].load_config().seed)
        group = [evaluations[p] for p in members]
        label = re.sub(r"\+seed=\d+$", "", runs[members[0]].name)
        seeds = ", ".join(str(runs[p].load_config().seed) for p in members)
        for name in shared_variants(group, variant):
            accuracies = [_accuracy_of(evaluation, name) for evaluation in group]
            rows = [
                [
                    f"{label}/{name}",
                    seeds,
                    f"{np.mean(accuracies):.1f}, SD {np.std(accuracies, ddof=1):.1f}",
                    f"{min(accuracies):.1f} to {max(accuracies):.1f}",
                ]
            ]
            tables.append(
                (
                    f"{name}: runs that differ by the seed only",
                    ["Run", "Seeds", "Accuracy: mean, SD", "Accuracy: min to max"],
                    rows,
                )
            )
    return tables


def stability_tables(
    runs: Sequence[RunDirectory], evaluations: Sequence[RunEvaluation]
) -> list[TableData]:
    """How often the two halves of a DeLLMa run's rankings decide the same. The samples stay;
    only which half of the answers is read changes."""
    rows = []
    for run, evaluation in zip(runs, evaluations, strict=True):
        for name, agreement in split_half_agreement(run).items():
            rows.append([variant_name(evaluation, name), f"{agreement:.1f}"])
    return [
        (
            f"Same action from either half of the rankings, % (mean of {HALVES} random splits)",
            ["Run", "Same action"],
            rows,
        )
    ]


def split_half_agreement(run: RunDirectory) -> dict[str, float]:
    """Per aggregation: the share of problems in which a decision read from each half of the
    run's rankings is the same, averaged over `HALVES` random splits."""
    config = run.load_config()
    if not isinstance(config.method, DeLLMaConfig):
        raise ComparisonError(f"{run.name} is not a DeLLMa run; it has no rankings to split")
    problems = {problem.id: problem for problem in Domain(config.domain).problems()}
    records = run.load_records(DeLLMaRecord)
    rng = np.random.default_rng(HALVES_SEED)
    same, total = Counter(), Counter()
    for _ in range(HALVES):
        for problem_id, record in records.items():
            problem = problems[problem_id]
            order = rng.permutation(len(record.rankings))
            first, second = order[: len(order) // 2], order[len(order) // 2 :]
            for name, aggregation in config.method.aggregations.items():
                total[name] += 1
                same[name] += _decide_from(
                    record, first, problem.size, aggregation
                ) == _decide_from(record, second, problem.size, aggregation)
    return {name: 100 * same[name] / total[name] for name in total}


def _decide_from(
    record: DeLLMaRecord,
    minibatches: Sequence[int],
    n_actions: int,
    aggregation: AggregationConfig,
) -> int:
    return decide_by_expected_utility(
        [sample.action for sample in record.plan.samples],
        [record.plan.batches[i] for i in minibatches],
        [record.rankings[i].rank for i in minibatches],
        n_actions,
        aggregation,
    ).action


def _variant_of(evaluation: RunEvaluation, variant: str) -> str:
    """The run's variant called `variant`; a run with a single variant stands in for any."""
    names = [v.variant for v in evaluation.variants]
    if len(names) == 1:
        return names[0]
    if variant not in names:
        raise ComparisonError(
            f"{variant_name(evaluation, variant)} does not exist; its variants: {', '.join(names)}"
        )
    return variant


def _pairs(
    decisions: Sequence[Decisions], reference: int | None
) -> list[tuple[Decisions, Decisions]]:
    """A against B for every comparison: each run against run number `reference`, or every
    pair in the order given."""
    if reference is None:
        return list(combinations(decisions, 2))
    first = decisions[reference]
    return [(first, d) for d in decisions if d is not first]


def _accuracy_of(evaluation: RunEvaluation, variant: str) -> float:
    name = _variant_of(evaluation, variant)
    return next(v.overall.accuracy for v in evaluation.variants if v.variant == name)


def _accuracy_table(name: str, decisions: Sequence[Decisions], common: Sequence[str]) -> TableData:
    rows = []
    for d in decisions:
        outcomes = [d.outcomes[i] for i in common]
        rows.append(
            [
                d.name,
                str(len(outcomes)),
                _percent(_accuracy(d.outcomes, common)),
                _percent(_utility(d.outcomes, common)),
                _p(
                    random_choice_p_value(
                        [o.size for o in outcomes], sum(o.correct for o in outcomes)
                    )
                ),
            ]
        )
    return (
        f"{name}: on the {len(common)} problems every run finished",
        ["Run", "Problems", "Accuracy", "Norm. utility", "P(random at least as good)"],
        rows,
    )


def _difference_table(name: str, pairs: Sequence[tuple[Decisions, Decisions]]) -> TableData:
    comparisons = [compare(a, b) for a, b in pairs]
    adjusted = holm([c.p_value for c in comparisons])
    rows = [
        [c.a, c.b, _percent(c.accuracy_a), _percent(c.accuracy_b), *_difference_cells(c, p)]
        for c, p in zip(comparisons, adjusted, strict=True)
    ]
    return (f"{name}: paired differences, A - B", ["A", "B", "Acc. A", "Acc. B", *DIFFERENCE], rows)


def _difference_cells(c: Comparison, p_holm: float, *, tested_only: bool = False) -> list[str]:
    low, high = c.interval
    cells = [f"{c.difference:+.1f} [{low:+.1f}; {high:+.1f}]", f"{c.p_value:.3f}", f"{p_holm:.3f}"]
    return cells if tested_only else [*cells, f"{c.only_a}/{c.only_b}", f"{c.same_action:.0f}%"]


def _on(decisions: Decisions, problem_ids: Sequence[str]) -> Decisions:
    return Decisions(decisions.name, {i: decisions.outcomes[i] for i in problem_ids})


def _accuracy(outcomes: Mapping[str, ProblemOutcome], problem_ids: Sequence[str]) -> float:
    return 100 * float(np.mean([outcomes[i].correct for i in problem_ids]))


def _utility(outcomes: Mapping[str, ProblemOutcome], problem_ids: Sequence[str]) -> float:
    return float(np.mean([outcomes[i].normalized_utility for i in problem_ids]))


def _percent(value: float) -> str:
    return f"{value:.1f}"


def _p(value: float) -> str:
    return f"{value:.3f}" if value >= 0.001 else "<0.001"


def _interval(differences: Sequence[int]) -> tuple[float, float]:
    """Percentile bootstrap of the mean difference over the problems, in percentage points."""
    draws = np.random.default_rng(BOOTSTRAP_SEED).choice(
        differences, size=(BOOTSTRAP_SAMPLES, len(differences))
    )
    low, high = np.percentile(100 * draws.mean(axis=1), [2.5, 97.5])
    return float(low), float(high)


def without_seed(config) -> str:
    """The config as text, without the seed: runs with the same text differ by the seed only."""
    dump = config.model_dump(mode="json")
    del dump["seed"]
    return json.dumps(dump, sort_keys=True)
