"""What the rankings a DeLLMa run saved are worth, read again without the LLM.

A run's samples, minibatches and rankings are a utility table: the utility of every situation it
sampled with every action. The tables here say what such a table is made of and what it decides
under other probabilities. The situations were sampled from the run's own forecast, so a sample
already stands for the probability of its situation: weighing it by that probability once more
makes the forecast sharper, against it flatter. Another forecast's probabilities weigh a
situation by its probability under that forecast over the run's own (importance weights); few
situations then often carry most of the weight, so the effective sample size stands next to every
accuracy, and so does the table's paired difference from the table sampled from the deciding
forecast. A table also decides with only some of its situations carrying the decision, drawn at
random, which says what a run decides with fewer samples. Runs that differ by the seed only are
read together: as several tables of the same problems, pooled, and against each other. The last
two tables show what the ranker was asked, and how often it gave the same order when it compared
the same two samples twice.
"""

import math
import re
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path

import numpy as np

from dellma.beliefs import Marginal
from dellma.compare import Comparison, Decisions, compare, holm, without_seed
from dellma.config import ExperimentConfig
from dellma.domain import Domain
from dellma.evaluation import ProblemOutcome, outcome
from dellma.forecasting import ArtifactStore
from dellma.ground_truth import build_ground_truth
from dellma.methods.base import Decision
from dellma.methods.dellma import (
    DeLLMaConfig,
    DeLLMaRecord,
    JevForecasting,
    LLMForecasting,
    OracleJevForecasting,
    ShuffledJevForecasting,
    UniformForecasting,
)
from dellma.methods.fixed_utility import effective_sample_size
from dellma.methods.utility import (
    AggregationConfig,
    expected_utilities,
    fit_utilities,
    is_valid_ranking,
    ranked_sample_ids,
    sample_utilities,
)
from dellma.problem import DecisionProblem
from dellma.report import MISSING, TableData
from dellma.storage import RunDirectory
from dellma.workspace import Workspace

type Weighing = Callable[["Table"], np.ndarray]
"""The weight of every sample of a table in the expected utility of its action."""
type Marginals = Mapping[str, Marginal]
"""A cached forecast: per state variable, the probability of each of its values."""
type Situation = tuple[str, ...]
"""The values of a sample's state variables, in the order of the problem."""

POWERS = (("Sharper: squared", 1.0), ("The run", 0.0), ("Flatter: square root", -0.5))
"""Weighing every situation by the run's own probabilities to a power, on top of the sampling
from them: 0 is the run itself, 1 counts the probability of a situation twice, -1/2 against it."""
RUN = POWERS[1][0]
EQUAL = "Every situation equal"
"""Each distinct situation of a table weighs the same, however often the run sampled it."""
DIFFERING = ((0, "0"), (1, "1"), (2, "2"), (3, "3-4"), (5, "5+"))
"""How many state variables two compared situations differ in; 3 stands for 3 or 4, 5 for more."""
NEVER_WINS = -1e9
"""The expected utility of an action none of whose situations weighs anything."""
DRAWS = 200
"""How many times the situations that carry a decision are drawn at random, to average over."""


class RankingsError(ValueError):
    pass


@dataclass
class Table:
    """One finished problem of one run: its samples and rankings, the forecast they came from,
    and the true utility of every action."""

    problem: DecisionProblem
    record: DeLLMaRecord
    truth: list[float]
    sampler: str
    """The forecast the situations were sampled from, by name."""
    sampled_with: Marginals
    """That forecast: per state variable, the probability of each of its values."""
    forecast_of: Callable[[str], Marginals] = field(repr=False)
    _utilities: dict[str, np.ndarray] = field(default_factory=dict, repr=False)
    _logged: dict[str, np.ndarray] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        if not np.isfinite(self.sampled).all():
            raise RankingsError(
                f"{self.problem.id}: the run sampled a situation that its own forecast now rules "
                "out; the forecasting artifacts were regenerated after the run"
            )

    def actions(self) -> np.ndarray:
        return np.array([sample.action for sample in self.record.plan.samples])

    def situations(self) -> list[Situation]:
        """What two samples share when they describe the same situation."""
        variables = list(self.problem.state_variables)
        return [tuple(sample.state[variable] for variable in variables) for sample in self.samples]

    @property
    def samples(self) -> Sequence:
        return self.record.plan.samples

    def utilities(self, aggregation: AggregationConfig) -> np.ndarray:
        """The fitted utility of every sample under `aggregation`."""
        key = aggregation.model_dump_json()
        if key not in self._utilities:
            self._utilities[key] = sample_utilities(
                self.actions().tolist(),
                self.record.plan.batches,
                [ranking.rank for ranking in self.record.rankings],
                aggregation,
            )
        return self._utilities[key]

    @property
    def sampled(self) -> np.ndarray:
        """The log-probability of every sample's situation under the forecast the run sampled it
        from (a forecast never rules out what was sampled from it, unless it was regenerated)."""
        if "sampled" not in self._logged:
            self._logged["sampled"] = self._log_probabilities(self.sampled_with, self.sampler)
        return self._logged["sampled"]

    def log_probabilities(self, forecast: str) -> np.ndarray:
        """The log-probability of every sample's situation under a cached forecast: -inf where the
        forecast rules the situation out. Every sampled value has to be on the forecast's grid."""
        if forecast not in self._logged:
            self._logged[forecast] = self._log_probabilities(self.forecast_of(forecast), forecast)
        return self._logged[forecast]

    def sampled_from(self, forecast: str) -> bool:
        """Whether the situations were sampled from the forecast that `forecast` names."""
        return self.forecast_of(forecast) == self.sampled_with

    def _log_probabilities(self, marginals: Marginals, forecast: str) -> np.ndarray:
        missing = [v for v in self.problem.state_variables if v not in marginals]
        if missing:
            raise RankingsError(f"The {forecast} forecast has no state variable {missing[0]!r}")
        logged = np.zeros(len(self.samples))
        for variable in self.problem.state_variables:
            logged += [
                math.log(p) if p > 0 else -math.inf
                for p in (
                    _probability(marginals[variable], s.state[variable], variable, forecast)
                    for s in self.samples
                )
            ]
        return logged

    def expected_utilities(self, aggregation: AggregationConfig, weights: np.ndarray) -> np.ndarray:
        return np.array(
            expected_utilities(
                self.utilities(aggregation), self.actions(), self.problem.size, weights
            )
        )


@dataclass(frozen=True)
class Tables:
    """The tables of runs that differ by the seed only, one per problem."""

    label: str
    seeds: str
    sampler: str
    """The forecast every run of the group sampled its situations from, by name."""
    aggregations: Mapping[str, AggregationConfig]
    by_problem: Mapping[str, Sequence[Table]]
    problems: Mapping[str, DecisionProblem]

    @property
    def name(self) -> str:
        seeds = self.seeds.split(", ")
        runs = self.label if len(seeds) == 1 else f"{self.label} (seeds {self.seeds})"
        return f"{runs}, from {self.sampler}"

    @property
    def flat(self) -> list[Table]:
        return [table for members in self.by_problem.values() for table in members]


def load_tables(
    workspace: Workspace, runs: Sequence[RunDirectory], jev: str | None = None
) -> list[Tables]:
    """The tables of DeLLMa runs, one `Tables` for the runs that differ by the seed only, in the
    order given. `jev` names the Jev preset behind the forecasts `jev`, `oracle` and `shuffled-N`
    read on the tables; the forecast a run sampled from is always its own preset's."""
    groups: dict[str, list[RunDirectory]] = {}
    for run in runs:
        config = run.load_config()
        if not isinstance(config.method, DeLLMaConfig):
            raise RankingsError(f"{run.name} is not a DeLLMa run: it saved no rankings")
        groups.setdefault(without_seed(config), []).append(run)
    loaded = []
    for members in groups.values():
        members = sorted(members, key=lambda run: run.load_config().seed)
        config = members[0].load_config()
        domain = Domain(config.domain)
        ground_truth = build_ground_truth(config.domain.ground_truth, workspace)
        own = config.jev.name if config.jev else None
        sampler = sampler_name(config.method)
        sampled_with = _forecasts(workspace, config, own)(sampler)
        forecast_of = _forecasts(workspace, config, jev or own)
        by_problem: dict[str, list[Table]] = {}
        problems: dict[str, DecisionProblem] = {}
        for run in members:
            records = run.load_records(DeLLMaRecord)
            for problem in domain.problems():
                if problem.id in records:
                    problems[problem.id] = problem
                    by_problem.setdefault(problem.id, []).append(
                        Table(
                            problem,
                            records[problem.id],
                            ground_truth.utilities(problem.products),
                            sampler,
                            sampled_with,
                            forecast_of,
                        )
                    )
        loaded.append(
            Tables(
                _label(members[0], config),
                ", ".join(str(run.load_config().seed) for run in members),
                sampler,
                config.method.aggregations,
                by_problem,
                problems,
            )
        )
    return loaded


def sampler_name(method: DeLLMaConfig) -> str:
    """The forecast a DeLLMa config samples its situations from, by name."""
    match method.forecasting:
        case UniformForecasting():
            return "uniform"
        case LLMForecasting():
            return "llm"
        case JevForecasting():
            return "jev"
        case OracleJevForecasting():
            return "oracle"
        case ShuffledJevForecasting(draw=draw):
            return f"shuffled-{draw}"


def table_variants(tables: Sequence[Tables], variant: str | None = None) -> list[str]:
    """The variants to read the tables by: `variant`, or else those every group of tables has."""
    if variant is not None:
        for group in tables:
            _aggregation_of(group, variant)
        return [variant]
    shared = set.intersection(*(set(group.aggregations) for group in tables))
    if not shared:
        raise RankingsError("the runs share no variant; choose one with --variant")
    return sorted(shared)


def weighings() -> list[tuple[str, Weighing]]:
    """The ways to weigh the situations of a table with its own forecast's probabilities."""
    return [(name, by_probability(power)) for name, power in POWERS] + [
        (EQUAL, every_situation_equal)
    ]


def by_probability(power: float, forecast: str | None = None) -> Weighing:
    """A situation weighs its probability under a forecast to a power: the run's own by default,
    on top of the sampling from it; another forecast's over the run's own (importance weights)."""

    def weigh(table: Table) -> np.ndarray:
        sampled = table.sampled
        logged = sampled if forecast is None else table.log_probabilities(forecast) - sampled
        return power_weights(logged, power)

    return weigh


def power_weights(logged: np.ndarray, power: float) -> np.ndarray:
    """Weights proportional to the probabilities to a power, the largest of them 1; a situation
    of zero probability weighs nothing whatever the power."""
    scaled = np.full_like(logged, -np.inf)
    finite = np.isfinite(logged)
    scaled[finite] = power * logged[finite]
    largest = scaled.max()
    return np.zeros_like(scaled) if not np.isfinite(largest) else np.exp(scaled - largest)


def effective_situations(table: Table) -> float:
    """How many situations effectively make up a table when every sample counts: the squared
    number of samples per action over the summed squares of the situations' copies. It is the
    number of samples when no situation was sampled twice, and 1 when one was sampled always."""
    copies = np.array([*Counter(table.situations()).values()]) / table.problem.size
    return float(copies.sum() ** 2 / (copies**2).sum())


def every_situation_equal(table: Table) -> np.ndarray:
    """A situation weighs 1 over the number of times it was sampled."""
    copies = Counter(table.situations())
    return np.array([1 / copies[situation] for situation in table.situations()])


def decisions_of(tables: Tables, variant: str, weighing: Weighing, name: str) -> Decisions:
    """What weighing the tables' situations decides on every problem; runs pooled by the seed
    share their expected utilities equally."""
    aggregation = _aggregation_of(tables, variant)
    outcomes = {}
    for problem_id, members in tables.by_problem.items():
        expected = np.mean(
            [member.expected_utilities(aggregation, weighing(member)) for member in members],
            axis=0,
        )
        expected = np.where(np.isfinite(expected), expected, NEVER_WINS)
        decision = Decision(int(np.argmax(expected)), tuple(float(e) for e in expected))
        outcomes[problem_id] = outcome(tables.problems[problem_id], decision, members[0].truth)
    return Decisions(name, outcomes)


def situation_table(tables: Sequence[Tables]) -> TableData:
    """How many situations the tables hold, per action."""
    rows = []
    for group in tables:
        sampled, distinct, effective = [], [], []
        for table in group.flat:
            sampled.append(len(table.samples) // table.problem.size)
            distinct.append(len(set(table.situations())))
            effective.append(effective_situations(table))
        rows.append([group.name, *_means(sampled, distinct, effective)])
    return (
        "Situations per action in the tables (means over problems)",
        ["Table sampled from", "Samples", "Distinct situations", "Effective situations"],
        rows,
    )


def seed_table(tables: Sequence[Tables], variant: str) -> TableData:
    """Runs that differ by the seed only: on how many problems they all take the same action, and
    on how many problems 0, 1, ... of them are right."""
    pooled = [group for group in tables if len(next(iter(group.by_problem.values()))) > 1]
    if not pooled:
        return ("", [], [])
    seeds = max(len(next(iter(group.by_problem.values()))) for group in pooled)
    rows = []
    for group in pooled:
        aggregation = _aggregation_of(group, variant)
        same, right = 0, Counter()
        for members in group.by_problem.values():
            chosen = [
                int(np.argmax(m.expected_utilities(aggregation, by_probability(0.0)(m))))
                for m in members
            ]
            same += len(set(chosen)) == 1
            right[
                sum(
                    member.truth[a] == max(member.truth)
                    for a, member in zip(chosen, members, strict=True)
                )
            ] += 1
        rows.append(
            [
                group.name,
                group.seeds,
                _percent(100 * same / len(group.by_problem)),
                *(str(right[k]) if k <= len(members) else MISSING for k in range(seeds + 1)),
            ]
        )
    return (
        f"{variant}: the same tables run again with another seed; problems right in k of the seeds",
        [
            "Table sampled from",
            "Seeds",
            "Same action in every seed, %",
            *(f"Right in {k}" for k in range(seeds + 1)),
        ],
        rows,
    )


def weighing_tables(
    tables: Sequence[Tables],
    variant: str,
    split_by: str | None = None,
    products: Mapping[str, Sequence[str]] | None = None,
) -> list[TableData]:
    """The same tables decided with their situations weighed differently: the accuracy, the tables
    as runs against each other, the paired differences against the run itself, and with
    `split_by` the same on the problems with and without that product."""
    if not tables:
        return []
    ways = weighings()
    names = [name for name, _ in ways]
    others = [name for name in names if name != RUN]
    decided = [
        {name: decisions_of(group, variant, weighing, name) for name, weighing in ways}
        for group in tables
    ]
    common = _common([decisions[RUN] for decisions in decided])
    header = ["Table sampled from", *names]

    def accuracies(ids: Sequence[str]) -> list[list[str]]:
        return [
            [group.name, *(_accuracy(d[name].outcomes, ids) for name in names)]
            for group, d in zip(tables, decided, strict=True)
        ]

    out = [
        (
            f"{variant}: the same tables, their situations weighed differently; accuracy on the "
            f"{len(common)} problems every table has",
            header,
            accuracies(common),
        ),
        against_each_other(decided, tables, variant, common),
    ]
    comparisons = [[compare(d[name], d[RUN]) for name in others] for d in decided]
    rows = []
    for group, row, adjusted in zip(
        tables,
        comparisons,
        [holm([c.p_value for c in row]) for row in comparisons],
        strict=True,
    ):
        cells = [
            f"{c.difference:+.1f} [{c.interval[0]:+.1f}; {c.interval[1]:+.1f}], p {p:.3f}"
            for c, p in zip(row, adjusted, strict=True)
        ]
        rows.append([group.name, *cells])
    out.append(
        (
            f"{variant}: paired differences against the run itself, pp [95% CI]; exact test, "
            "Holm within a row",
            ["Table sampled from", *(f"{name} - run" for name in others)],
            rows,
        )
    )
    if split_by:
        for part, ids in _parts(split_by, common, products or {}):
            out.append(
                (f"{variant}: situations weighed differently, {part}", header, accuracies(ids))
            )
            out.append(against_each_other(decided, tables, variant, ids, f", {part}"))
    return out


def against_each_other(
    decided: Sequence[Mapping[str, Decisions]],
    tables: Sequence[Tables],
    variant: str,
    problem_ids: Sequence[str],
    where: str = "",
) -> TableData:
    """The tables as runs, their seeds pooled, against each other on the given problems."""
    runs = [
        Decisions(group.name, {i: d[RUN].outcomes[i] for i in problem_ids})
        for group, d in zip(tables, decided, strict=True)
    ]
    comparisons = [compare(a, b) for a, b in combinations(runs, 2)]
    adjusted = holm([c.p_value for c in comparisons])
    rows = [
        [c.a, c.b, _difference(c, p), f"{c.only_a}/{c.only_b}"]
        for c, p in zip(comparisons, adjusted, strict=True)
    ]
    return (
        f"{variant}: the tables as runs, seeds pooled, against each other{where}; A - B, pp "
        "[95% CI]; exact test, Holm over the table",
        ["A", "B", "Difference", "Only A / only B right"],
        rows,
    )


def reweighing_tables(
    tables: Sequence[Tables],
    forecasts: Sequence[str],
    variant: str,
    split_by: str | None = None,
    products: Mapping[str, Sequence[str]] | None = None,
) -> list[TableData]:
    """Other forecasts' probabilities on the same tables: the accuracy each decides to, the
    effective sample size of its weights, and every table's paired difference from the table
    sampled from the deciding forecast (the first of them in the order given), and with
    `split_by` the same on the problems with and without that product."""
    if not tables or not forecasts:
        return []
    decided, sizes = [], []
    for group in tables:
        row, row_sizes = {}, {}
        for forecast in forecasts:
            weighing = by_probability(1.0, forecast)
            row[forecast] = decisions_of(group, variant, weighing, forecast)
            row_sizes[forecast] = float(
                np.median(
                    [
                        effective_sample_size(weighing(table), table.actions())
                        for table in group.flat
                    ]
                )
            )
        decided.append(row)
        sizes.append(row_sizes)
    common = _common([row[forecasts[0]] for row in decided])
    native = [
        next(
            (
                index
                for index, group in enumerate(tables)
                if any(table.sampled_from(forecast) for table in group.flat)
            ),
            None,
        )
        for forecast in forecasts
    ]
    header = ["Table sampled from", *(f"Decided with {f}" for f in forecasts)]

    def rows(ids: Sequence[str]) -> list[list[str]]:
        return [
            [
                group.name,
                *(f"{_accuracy(d[f].outcomes, ids)} ({size[f]:.1f})" for f in forecasts),
            ]
            for group, d, size in zip(tables, decided, sizes, strict=True)
        ]

    def on(index: int, column: int, ids: Sequence[str]) -> Decisions:
        forecast = forecasts[column]
        return Decisions(tables[index].name, {i: decided[index][forecast].outcomes[i] for i in ids})

    def against_native(ids: Sequence[str]) -> list[list[str]]:
        """Every table against the table sampled from the forecast that decides its column."""
        rows = [[group.name] + [MISSING] * len(forecasts) for group in tables]
        if ids:
            for column, reference in enumerate(native):
                if reference is None:
                    continue
                others = [index for index in range(len(tables)) if index != reference]
                comparisons = [
                    compare(on(index, column, ids), on(reference, column, ids)) for index in others
                ]
                adjusted = holm([c.p_value for c in comparisons])
                for index, compared, p in zip(others, comparisons, adjusted, strict=True):
                    rows[index][column + 1] = _difference(compared, p)
        return rows

    against = "against the table sampled from the deciding forecast"
    out = [
        (
            f"{variant}: another forecast's probabilities on the same tables; accuracy (effective "
            f"sample size) on the {len(common)} problems every table has",
            header,
            rows(common),
        ),
        (
            f"{variant}: another forecast's probabilities on the same tables, {against}; pp "
            "[95% CI]; exact test, Holm within a column",
            header,
            against_native(common),
        ),
    ]
    if split_by:
        for part, ids in _parts(split_by, common, products or {}):
            out.append((f"{variant}: other forecasts' probabilities, {part}", header, rows(ids)))
            out.append(
                (
                    f"{variant}: other forecasts' probabilities, {against}, {part}",
                    header,
                    against_native(ids),
                )
            )
    return out


def thinning_tables(
    tables: Sequence[Tables],
    variant: str,
    kept: Sequence[int],
    draws: int = DRAWS,
    split_by: str | None = None,
    products: Mapping[str, Sequence[str]] | None = None,
) -> list[TableData]:
    """The same tables with only some of their situations carrying the decision, drawn at random
    per action: what a run decides with fewer samples per action, its seeds pooled as in the run
    and averaged over the draws; with `split_by` the same on the problems with and without that
    product."""
    if not tables or not kept:
        return []
    if any(size < 1 for size in kept):
        raise RankingsError("keep at least one situation per action")
    accuracy = []
    for index, group in enumerate(tables):
        aggregation = _aggregation_of(group, variant)
        share: dict[str, np.ndarray] = {}
        for number, (problem_id, members) in enumerate(group.by_problem.items()):
            problem = group.problems[problem_id]
            rng = np.random.default_rng([index, number])
            fitted = [member.utilities(aggregation) for member in members]
            owners = [member.actions() for member in members]
            right = np.zeros(len(kept))
            for _ in range(draws):
                for column, size in enumerate(kept):
                    expected = np.zeros(problem.size)
                    for values, own in zip(fitted, owners, strict=True):
                        for action in range(problem.size):
                            pool = np.flatnonzero(own == action)
                            if size > len(pool):
                                raise RankingsError(
                                    f"{group.name} has {len(pool)} samples of an action on "
                                    f"{problem_id}: fewer than the {size} to keep"
                                )
                            chosen = pool[rng.choice(len(pool), size, replace=False)]
                            expected[action] += values[chosen].mean()
                    expected /= len(members)
                    decision = Decision(int(np.argmax(expected)), tuple(float(e) for e in expected))
                    right[column] += outcome(problem, decision, members[0].truth).correct
            share[problem_id] = right / draws
        accuracy.append(share)
    common = sorted(set.intersection(*(set(share) for share in accuracy)))
    header = ["Table sampled from", *(f"{size} per action" for size in kept)]

    def rows(ids: Sequence[str]) -> list[list[str]]:
        return [
            [
                group.name,
                *(
                    _percent(100 * float(np.mean([share[i][column] for i in ids])))
                    if ids
                    else MISSING
                    for column in range(len(kept))
                ),
            ]
            for group, share in zip(tables, accuracy, strict=True)
        ]

    out = [
        (
            f"{variant}: the same tables with only some of their situations carrying the decision, "
            f"per action and seed, drawn at random; accuracy (mean over {draws} draws) on the "
            f"{len(common)} problems every table has",
            header,
            rows(common),
        )
    ]
    if split_by:
        for part, ids in _parts(split_by, common, products or {}):
            out.append(
                (f"{variant}: fewer situations carrying the decision, {part}", header, rows(ids))
            )
    return out


def comparison_table(tables: Sequence[Tables], variant: str) -> TableData:
    """What the ranker was asked: how many comparisons, between how different situations, how many
    rankings were no permutation, and how many comparisons the fitted utility reproduces."""
    rows = []
    for group in tables:
        compared = compared_of(group.flat, _aggregation_of(group, variant))
        rows.append(
            [
                group.name,
                f"{compared.pairs / len(group.flat):.0f}",
                *(
                    _percent(100 * compared.differing[bucket] / compared.pairs)
                    for bucket, _ in DIFFERING
                ),
                f"{compared.invalid}/{compared.rankings}",
                _percent(100 * compared.reproduced / compared.pairs),
            ]
        )
    return (
        f"{variant}: what the ranker was asked, per problem; the compared pairs by how many state "
        "variables their two situations differ in, %",
        [
            "Table sampled from",
            "Pairs compared",
            *(f"Differ in {label}" for _, label in DIFFERING),
            "Invalid rankings",
            "Fit reproduces, %",
        ],
        rows,
    )


def agreement_table(tables: Sequence[Tables], variant: str) -> TableData:
    """How often a comparison the ranker made twice gave the same order: by how different the two
    situations are, and by whether they share the action."""
    rows = []
    for group in tables:
        compared = compared_of(group.flat, _aggregation_of(group, variant))
        cells = []
        for same_action in (False, True):
            pairs = sum(compared.repeated[(same_action, bucket)] for bucket, _ in DIFFERING)
            cells.append(f"{pairs / len(group.flat):.1f}")
            cells += [
                _share(
                    compared.agreed[(same_action, bucket)], compared.repeated[(same_action, bucket)]
                )
                for bucket, _ in DIFFERING
            ]
        rows.append([group.name, *cells])
    header = ["Table sampled from"]
    for who in ("Different actions", "Same action"):
        header += [
            f"{who}: repeated",
            *(f"same order, differ in {label}" for _, label in DIFFERING),
        ]
    return (
        f"{variant}: a comparison made twice gives the same order again, % (repeated pairs per "
        "problem)",
        header,
        rows,
    )


@dataclass
class Compared:
    """What ranking the minibatches of some tables asked of the ranker."""

    pairs: int = 0
    """Comparisons: two samples of one minibatch, once per minibatch they share."""
    differing: Counter[int] = field(default_factory=Counter)
    """The comparisons by how many state variables the two situations differ in (`DIFFERING`)."""
    repeated: Counter[tuple[bool, int]] = field(default_factory=Counter)
    """Pairs of comparisons of the same two samples, by whether they share the action and by how
    many state variables their situations differ."""
    agreed: Counter[tuple[bool, int]] = field(default_factory=Counter)
    """The same, when both gave the same order."""
    rankings: int = 0
    invalid: int = 0
    reproduced: int = 0
    """The comparisons whose order the fitted utilities reproduce."""


def compared_of(tables: Sequence[Table], aggregation: AggregationConfig) -> Compared:
    compared = Compared()
    for table in tables:
        samples = table.samples
        variables = list(table.problem.state_variables)
        history: dict[tuple[int, int], list[bool]] = {}
        orders = []
        for batch, ranking in zip(table.record.plan.batches, table.record.rankings, strict=True):
            compared.rankings += 1
            compared.invalid += not is_valid_ranking(ranking.rank, len(batch))
            # a ranking that is no permutation may name a pair twice and another not at all
            order = list(
                dict.fromkeys(ranked_sample_ids(batch, ranking.rank, aggregation.ranking_repair))
            )
            orders.append(order)
            for a, b in combinations(order, 2):
                history.setdefault((min(a, b), max(a, b)), []).append(a < b)
        for (a, b), answers in history.items():
            bucket = _bucket(sum(samples[a].state[v] != samples[b].state[v] for v in variables))
            key = (samples[a].action == samples[b].action, bucket)
            compared.pairs += len(answers)
            compared.differing[bucket] += len(answers)
            for first, second in combinations(answers, 2):
                compared.repeated[key] += 1
                compared.agreed[key] += first == second
        utilities = fit_utilities(orders, len(samples), aggregation)
        compared.reproduced += sum(
            utilities[a] >= utilities[b] for order in orders for a, b in combinations(order, 2)
        )
    return compared


def _forecasts(
    workspace: Workspace, config: ExperimentConfig, jev: str | None
) -> Callable[[str], Marginals]:
    """Reads the cached forecasts of a run's artifacts by name, each once."""
    store = ArtifactStore.of(workspace, config.domain.name, config.artifacts_llm)
    preset = jev or (config.jev.name if config.jev else None)
    cache: dict[str, Marginals] = {}

    def forecast_of(name: str) -> Marginals:
        if name not in cache:
            path = _forecast_path(store, name, preset)
            beliefs = store.load_beliefs(path)
            if beliefs is None:
                raise RankingsError(
                    f"There is no cached forecast {name!r} of {config.artifacts_llm} on "
                    f"{config.domain.name}: {path.name} is missing"
                )
            cache[name] = {
                variable: Marginal.from_beliefs(values) for variable, values in beliefs.root.items()
            }
        return cache[name]

    return forecast_of


def _forecast_path(store: ArtifactStore, name: str, preset: str | None) -> Path:
    """The file of a cached forecast: the LLM's, the uniform one, a Jev preset's own (`jev`), one
    of its controls (`oracle`, `shuffled-N`), or another preset's, by its name."""
    if name == "llm":
        return store.beliefs_path
    if name == "uniform":
        return store.uniform_beliefs_path
    if preset is None:
        raise RankingsError(f"The forecast {name!r} belongs to a Jev preset: name it with --jev")
    control = name == "oracle" or name.startswith("shuffled-")
    return store.jev_beliefs_path(
        f"{preset}.{name}" if control else preset if name == "jev" else name
    )


def _probability(marginal: Marginal, value: str, variable: str, forecast: str) -> float:
    if value not in marginal.values:
        raise RankingsError(
            f"The {forecast} forecast has no value {value!r} of state variable {variable!r}, "
            "although the run sampled it: the forecasting artifacts were regenerated after the run"
        )
    return marginal.probabilities[marginal.values.index(value)]


def _label(run: RunDirectory, config: ExperimentConfig) -> str:
    jev = f" · {config.jev.name}" if config.jev else ""
    return f"{config.llm.name}{jev} · {re.sub(r'\+seed=\d+$', '', run.name)}"


def _aggregation_of(tables: Tables, variant: str) -> AggregationConfig:
    try:
        return tables.aggregations[variant]
    except KeyError:
        raise RankingsError(
            f"{tables.name} has no variant {variant!r}; its variants: "
            f"{', '.join(tables.aggregations)}"
        ) from None


def _bucket(differing: int) -> int:
    return differing if differing < 3 else (3 if differing <= 4 else 5)


def _common(decisions: Sequence[Decisions]) -> list[str]:
    return sorted(set.intersection(*(set(d.outcomes) for d in decisions)))


def _parts(
    product: str, problem_ids: Sequence[str], products: Mapping[str, Sequence[str]]
) -> list[tuple[str, list[str]]]:
    known = sorted({p for members in products.values() for p in members})
    if product not in known:
        raise RankingsError(f"{product!r} is not a product of the domain: {', '.join(known)}")
    with_product = [i for i in problem_ids if product in products.get(i, [])]
    return [
        (f"problems with {product}", with_product),
        (f"problems without {product}", [i for i in problem_ids if i not in with_product]),
    ]


def _difference(compared: Comparison, p_holm: float) -> str:
    low, high = compared.interval
    return f"{compared.difference:+.1f} [{low:+.1f}; {high:+.1f}], p {p_holm:.3f}"


def _accuracy(outcomes: Mapping[str, ProblemOutcome], problem_ids: Sequence[str]) -> str:
    if not problem_ids:
        return MISSING
    return _percent(100 * float(np.mean([outcomes[i].correct for i in problem_ids])))


def _means(*columns: Sequence[float]) -> list[str]:
    return [f"{np.mean(column):.1f}" for column in columns]


def _share(part: int, whole: int) -> str:
    return _percent(100 * part / whole) if whole else MISSING


def _percent(value: float) -> str:
    return f"{value:.1f}"
