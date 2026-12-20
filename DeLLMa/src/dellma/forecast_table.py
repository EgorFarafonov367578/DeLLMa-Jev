"""A Markdown table comparing state forecasts with the realized state (agriculture only).

The rows are the forecasts cached by `dellma run` and the actual outcome (`realized.py`); the
columns are the state variables of one decision problem. The table ends with the quality of
each forecast on the observed variables: Brier score and log loss against the realized category
(top-1 hits, ties and the probability of the realized category alongside), then every pair of
forecasts against each other on the same variables.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations
from math import log
from pathlib import Path
from typing import Any

import numpy as np

from dellma.beliefs import Marginal, StateBeliefs
from dellma.compare import mcnemar_exact
from dellma.domain import Domain, DomainConfig
from dellma.forecasting import ArtifactStore
from dellma.realized import DEFAULT_STABLE_BAND, NOT_OBSERVED, RealizedState
from dellma.workspace import Workspace


@dataclass(frozen=True)
class ForecastRow:
    name: str
    probabilities: dict[str, dict[str, float]]


@dataclass(frozen=True)
class ActualOutcome:
    variables: dict[str, str]
    probabilities: dict[str, dict[str, float]]
    source: tuple[Path, Path]


@dataclass(frozen=True)
class ForecastTable:
    variables: dict[str, str]
    rows: list[ForecastRow]
    actual: ActualOutcome
    context: dict[str, Any]


LOG_LOSS_CLIP = 1e-15
"""Forecasts giving the realized category less than this are clipped in the log loss."""
BOOTSTRAP_SAMPLES = 20_000
"""Resamples of the variables behind one confidence interval."""
BOOTSTRAP_SEED = 0
_OFF_THE_GRID = object()
"""Marks an observed outcome that no value of the forecast's grid stands for."""


@dataclass(frozen=True)
class VariableLoss:
    """Score of one forecast on one state variable with an observed outcome."""

    actual: str
    """The realized label, e.g. "+23.0% (increase)"."""
    probability_of_actual: float
    """The probability the forecast gave to the realized category."""
    top1: bool
    """The unique argmax of the forecast is the realized category."""
    tied: bool
    """Several categories share the argmax, so top-1 is not decisive here."""
    brier: float
    """The multiclass Brier score: sum of (p - one-hot of the realized category) squared."""
    log_loss: float
    """-ln(p of the realized category), clipped below at LOG_LOSS_CLIP."""


@dataclass(frozen=True)
class ForecastScore:
    """The losses of one forecast row, aggregated over the variables with observed outcomes."""

    name: str
    losses: dict[str, VariableLoss]

    @property
    def observed(self) -> int:
        return len(self.losses)

    @property
    def hits(self) -> int:
        return sum(loss.top1 for loss in self.losses.values())

    @property
    def ties(self) -> int:
        return sum(loss.tied for loss in self.losses.values())

    @property
    def brier(self) -> float | None:
        return _mean(loss.brier for loss in self.losses.values())

    @property
    def log_loss(self) -> float | None:
        return _mean(loss.log_loss for loss in self.losses.values())

    @property
    def probability_of_actual(self) -> float | None:
        return _mean(loss.probability_of_actual for loss in self.losses.values())


@dataclass(frozen=True)
class LossComparison:
    """Forecast A against forecast B by one loss, on the variables both are scored on."""

    difference: float
    """Mean over the variables of A's loss minus B's; below 0, A is the better forecast."""
    interval: tuple[float, float]
    """Bootstrap confidence interval of the difference, resampling the variables."""
    better: int
    """Variables on which A's loss is the lower."""
    worse: int
    p_value: float
    """Two-sided sign test on the variables where the two forecasts differ."""


@dataclass(frozen=True)
class ForecastComparison:
    a: str
    b: str
    variables: int
    brier: LossComparison
    log_loss: LossComparison
    distance: float
    """Mean total variation distance between the two forecasts over the variables: how different
    they are, whatever their quality."""


def forecast_comparisons(
    scores: Sequence[ForecastScore], rows: Sequence[ForecastRow]
) -> list[ForecastComparison]:
    """Every pair of forecasts, in the order given, on the variables both are scored on."""
    probabilities = {row.name: row.probabilities for row in rows}
    return [_comparison(a, b, probabilities) for a, b in combinations(scores, 2)]


def confidence(score: ForecastScore, row: ForecastRow) -> float | None:
    """A forecast's mean largest probability over the variables it is scored on."""
    return _mean(max(row.probabilities[v].values()) for v in score.losses)


def forecast_table(
    workspace: Workspace,
    domain_name: str,
    llm_name: str,
    problem_id: str | None = None,
    *,
    jev_name: str | Sequence[str] | None = None,
    stable_band: float | None = None,
) -> ForecastTable:
    """Read cached forecasting artifacts and realized outcomes (no LLM calls). `stable_band`
    defaults to the domain's, then to `DEFAULT_STABLE_BAND`."""
    domain_config = _domain(workspace, domain_name)
    domain = Domain(domain_config)
    problem = domain.full_problem() if problem_id is None else _problem(domain, problem_id)
    if stable_band is None:
        stable_band = (
            DEFAULT_STABLE_BAND if domain_config.stable_band is None else domain_config.stable_band
        )
    store = ArtifactStore.of(workspace, domain_config.name, llm_name)
    llm = _probabilities(_load(store, store.beliefs_path), problem.state_variables)
    rows = [ForecastRow(f"LLM ({llm_name})", llm)]
    jev_names = [jev_name] if isinstance(jev_name, str) else list(jev_name or ())
    for name in jev_names:
        jev = _probabilities(_load(store, store.jev_beliefs_path(name)), problem.state_variables)
        rows.append(ForecastRow(_model_row(name), jev))
    uniform_path = store.uniform_beliefs_path
    rows.append(
        ForecastRow("Uniform", _probabilities(_load(store, uniform_path), problem.state_variables))
    )
    realized = RealizedState.load(workspace, domain_config, problem.state_variables)
    grid = rows[0].probabilities
    actual = ActualOutcome(
        {variable: realized.label(variable, stable_band) for variable in problem.state_variables},
        {
            variable: _one_hot(realized, variable, grid[variable], stable_band)
            for variable in problem.state_variables
        },
        realized.source,
    )
    return ForecastTable(
        problem.state_variables,
        rows,
        actual,
        {
            "llm_name": llm_name,
            "jev_names": jev_names,
            "domain_name": domain_config.name,
            "problem_id": problem.id,
            "stable_band": stable_band,
        },
    )


def forecast_table_markdown(
    workspace: Workspace,
    domain_name: str,
    llm_name: str,
    problem_id: str,
    *,
    jev_name: str | Sequence[str] | None = None,
    stable_band: float | None = None,
) -> str:
    """Build a reproducible Markdown table from cached forecasting artifacts."""
    return markdown_forecast_table(
        forecast_table(
            workspace,
            domain_name,
            llm_name,
            problem_id,
            jev_name=jev_name,
            stable_band=stable_band,
        )
    )


def markdown_forecast_table(table: ForecastTable) -> str:
    """Render an already loaded table as Markdown, with forecast quality metrics."""
    return _markdown(
        table.variables,
        table.rows,
        table.actual,
        forecast_losses(table),
        **table.context,
    )


def forecast_losses(table: ForecastTable, clip: float = LOG_LOSS_CLIP) -> list[ForecastScore]:
    """Brier score and log loss of every forecast row against the realized state.

    Only variables with an observed outcome are scored, and the same observed set is used for
    every row. A forecast whose argmax is shared by several categories counts as a top-1 miss
    and is tallied in `ties`.
    """
    categories = {
        variable: category
        for variable in table.variables
        if (category := _actual_category(table, variable)) is not None
    }
    scores = []
    for row in table.rows:
        losses = {}
        for variable, category in categories.items():
            probabilities = row.probabilities[variable]
            best = max(probabilities.values())
            argmax = [value for value, probability in probabilities.items() if probability == best]
            probability = probabilities[category]
            losses[variable] = VariableLoss(
                actual=table.actual.variables[variable],
                probability_of_actual=probability,
                top1=len(argmax) == 1 and argmax[0] == category,
                tied=len(argmax) > 1,
                brier=sum(
                    (value_probability - (value == category)) ** 2
                    for value, value_probability in probabilities.items()
                ),
                log_loss=-log(max(probability, clip)),
            )
        scores.append(ForecastScore(row.name, losses))
    return scores


def plot_forecast_table(table: ForecastTable, output: Path) -> None:
    """Save a table image: forecast rows, state-variable columns, cell histograms."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    variables = list(table.variables)
    colors = ["#4c78a8", "#f58518", "#54a24b", "#808080"]
    figure, axes = plt.subplots(
        len(table.rows) + 1,
        len(variables),
        figsize=(2.55 * len(variables), 3.0 * (len(table.rows) + 1)),
        squeeze=False,
    )
    for column, variable in enumerate(variables):
        axes[0][column].set_title(variable, fontsize=10, pad=8)
    for row_index, row in enumerate(table.rows):
        for column, variable in enumerate(variables):
            axis = axes[row_index][column]
            values = list(row.probabilities[variable])
            probabilities = list(row.probabilities[variable].values())
            axis.bar(values, probabilities, color=colors[row_index % len(colors)])
            axis.set_ylim(0.0, 1.0)
            axis.set_yticks([0.0, 0.5, 1.0])
            axis.set_yticklabels(["0", ".5", "1"], fontsize=7)
            axis.tick_params(axis="x", labelsize=7, rotation=90)
            axis.grid(axis="y", alpha=0.18)
            if column == 0:
                axis.set_ylabel(row.name, fontsize=9)
    actual_row = len(table.rows)
    for column, variable in enumerate(variables):
        axis = axes[actual_row][column]
        probabilities = table.actual.probabilities[variable]
        axis.bar(probabilities.keys(), probabilities.values(), color="#d62728")
        axis.set_ylim(0.0, 1.0)
        axis.set_yticks([0.0, 0.5, 1.0])
        axis.set_yticklabels(["0", ".5", "1"], fontsize=7)
        axis.tick_params(axis="x", labelsize=7, rotation=90)
        axis.grid(axis="y", alpha=0.18)
        if column == 0:
            axis.set_ylabel("Actual", fontsize=9)
        note = {
            NOT_OBSERVED: "not observed\n(uniform)",
            _OFF_THE_GRID: "not on the\nforecast's grid",
        }.get(table.actual.variables[variable])
        if note:
            axis.text(
                0.5,
                0.9,
                note,
                transform=axis.transAxes,
                ha="center",
                va="top",
                fontsize=7,
                bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none"},
            )
    figure.suptitle(
        f"State forecasts — {table.context['domain_name']} / {table.context['problem_id']}",
        fontsize=14,
        y=0.995,
    )
    figure.text(
        0.01,
        0.01,
        f"stable band: |change| ≤ {table.context['stable_band']:.0%}",
        fontsize=8,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.97), h_pad=2.0, w_pad=1.2)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(figure)


def _domain(workspace: Workspace, name: str) -> DomainConfig:
    from dellma.config import load_domain

    return load_domain(workspace, name)


def _problem(domain: Domain, problem_id: str):
    problems = {problem.id: problem for problem in domain.problems()}
    if problem_id not in problems:
        available = ", ".join(problems)
        raise ValueError(f"Unknown problem {problem_id!r}; available problems: {available}")
    return problems[problem_id]


def _load(store: ArtifactStore, path: Path) -> StateBeliefs:
    beliefs = store.load_beliefs(path)
    if beliefs is None:
        raise FileNotFoundError(f"Forecasting artifact is missing: {path}")
    return beliefs


def _probabilities(beliefs: StateBeliefs, variables: dict[str, str]) -> dict[str, dict[str, float]]:
    missing = [variable for variable in variables if variable not in beliefs.root]
    if missing:
        raise ValueError(f"The forecast does not cover state variables: {', '.join(missing)}")
    distributions = {
        variable: Marginal.from_beliefs(beliefs.root[variable]) for variable in variables
    }
    return {
        variable: dict(zip(distribution.values, distribution.probabilities, strict=True))
        for variable, distribution in distributions.items()
    }


def _model_row(preset: str) -> str:
    """`Jev (jev-1.14)` for a Jev preset; another decisions model by its preset name."""
    return f"Jev ({preset})" if preset.startswith("jev") else preset


def _one_hot(
    realized: RealizedState, variable: str, values: Mapping[str, float], stable_band: float
) -> dict[str, float]:
    """The realized outcome on the forecast's value grid: one-hot. An unobserved outcome becomes
    uniform, and one that no value of the grid can stand for gets all zeros, so that it is
    scored like a gap."""
    value = realized.value(variable, list(values), stable_band)
    if value is not None:
        return {candidate: float(candidate == value) for candidate in values}
    if realized.changes[variable] is None:
        return {candidate: 1.0 / len(values) for candidate in values}
    return dict.fromkeys(values, 0.0)


def _actual_category(table: ForecastTable, variable: str) -> str | None:
    """The realized category on the forecast's value grid, or None when it is not observed or
    no value of the grid stands for it."""
    one_hot = table.actual.probabilities[variable]
    category = max(one_hot, key=one_hot.get)
    return category if one_hot[category] == 1.0 else None


def _markdown(
    variables: dict[str, str],
    rows: list[ForecastRow],
    actual: ActualOutcome,
    scores: list[ForecastScore],
    **context: Any,
) -> str:
    def cell(values: dict[str, float]) -> str:
        return "<br>".join(
            f"{value}: {probabilities:.1%}" for value, probabilities in values.items()
        )

    header = ["Run", *variables]
    lines = [
        f"# State forecasts: {context['domain_name']} / {context['problem_id']}",
        "",
        "Probabilities are renormalized from cached verbal beliefs (LLM), Jev scores "
        "or equal weights.",
        f"A realized price/yield change is stable when |change| ≤ {context['stable_band']:.0%}.",
        "",
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows:
        cells = [cell(row.probabilities[variable]) for variable in variables]
        lines.append("| " + " | ".join([row.name, *cells]) + " |")
    lines.append("| " + " | ".join(["Actual", *(actual.variables[v] for v in variables)]) + " |")
    lines += _metrics_lines(variables, rows, scores)
    lines += [
        "",
        "## Reproduce",
        "",
        "```bash",
        "cd DeLLMa",
        ".venv/bin/dellma forecast-table \\",
        f"  -d {context['domain_name']} -l {context['llm_name']} \\",
        f"  -p {context['problem_id']}",
    ]
    for name in context["jev_names"]:
        lines[-1] += f" -j {name}"
    lines += ["```", ""]
    return "\n".join(lines)


def _metrics_lines(
    variables: dict[str, str], rows: list[ForecastRow], scores: list[ForecastScore]
) -> list[str]:
    """Brier score and log loss of each forecast, and the probability it gave to the fact."""
    lines = [
        "",
        "## Forecast quality on the observed variables",
        "",
        "Brier score and log loss of each forecast against the realized category of every "
        "variable with an observed outcome; the same observed set is used for all forecasts, "
        "unobserved variables are gaps. Top-1 counts a hit when the forecast's unique argmax is "
        "the realized category; ties are the variables where several categories share the "
        f"argmax. Probabilities are clipped below at {LOG_LOSS_CLIP:g} in the log loss.",
        "",
        "| Forecast | observed | top-1 | ties | Brier ↓ | log loss ↓ | mean p(actual) | "
        "confidence |",
        "| " + " | ".join("---" for _ in range(8)) + " |",
    ]

    def number(value: float | None, format: str) -> str:
        return format.format(value) if value is not None else "—"

    for score in scores:
        observed = score.observed
        top1 = f"{score.hits}/{observed} ({score.hits / observed:.0%})" if observed else "—"
        lines.append(
            "| "
            + " | ".join(
                (
                    score.name,
                    str(observed),
                    top1,
                    str(score.ties),
                    number(score.brier, "{:.3f}"),
                    number(score.log_loss, "{:.3f}"),
                    number(score.probability_of_actual, "{:.1%}"),
                    number(
                        confidence(score, next(r for r in rows if r.name == score.name)), "{:.0%}"
                    ),
                )
            )
            + " |"
        )
    lines += _comparison_lines(variables, rows, scores)
    lines += [
        "",
        "### Probability of the realized category, by variable",
        "",
        "✓ top-1 hit · ≈ the argmax is tied · ✗ miss · — not observed.",
        "",
        "| Variable | " + " | ".join(row.name for row in rows) + " | Actual |",
        "| " + " | ".join("---" for _ in range(len(rows) + 2)) + " |",
    ]
    for variable in variables:
        cells = []
        for score in scores:
            loss = score.losses.get(variable)
            if loss is None:
                cells.append("—")
                continue
            mark = "✗" if not loss.top1 and not loss.tied else ("✓" if loss.top1 else "≈")
            cells.append(f"{loss.probability_of_actual:.1%} {mark}")
        lines.append("| " + " | ".join([variable, *cells, _actual_cell(scores, variable)]) + " |")
    if off_the_grid := _off_the_grid(scores, variables):
        lines += [
            "",
            "Scored like a gap: the outcome happened, but no value of the forecast's grid stands "
            "for it: " + ", ".join(off_the_grid) + ".",
        ]
    return lines


def _comparison_lines(
    variables: dict[str, str], rows: list[ForecastRow], scores: list[ForecastScore]
) -> list[str]:
    """Every pair of forecasts by Brier score and log loss on the same variables."""
    comparisons = forecast_comparisons(scores, rows)
    if not comparisons:
        return []
    return [
        "",
        "### Paired differences between forecasts, A - B",
        "",
        "Mean over the observed variables of A's loss minus B's; below 0, A is the better "
        "forecast by that loss. The interval resamples the variables; p is the two-sided sign "
        "test on the variables where the forecasts differ. The last column is how far apart the "
        "two forecasts are: their mean total variation distance.",
        "",
        "| A | B | Brier difference [95% CI] | A better / worse | p | log loss difference "
        "[95% CI] | A better / worse | p | distance |",
        "| " + " | ".join("---" for _ in range(9)) + " |",
        *(
            "| "
            + " | ".join(
                [
                    c.a,
                    c.b,
                    *_loss_cells(c.brier),
                    *_loss_cells(c.log_loss),
                    f"{c.distance:.3f}",
                ]
            )
            + " |"
            for c in comparisons
        ),
    ]


def _loss_cells(comparison: LossComparison) -> list[str]:
    low, high = comparison.interval
    return [
        f"{comparison.difference:+.3f} [{low:+.3f}; {high:+.3f}]",
        f"{comparison.better} / {comparison.worse}",
        f"{comparison.p_value:.3f}",
    ]


def _comparison(
    a: ForecastScore,
    b: ForecastScore,
    probabilities: Mapping[str, Mapping[str, Mapping[str, float]]],
) -> ForecastComparison:
    common = [v for v in a.losses if v in b.losses]
    distances = [
        _total_variation(probabilities[a.name][v], probabilities[b.name][v]) for v in common
    ]
    return ForecastComparison(
        a.name,
        b.name,
        len(common),
        _loss_comparison([a.losses[v].brier - b.losses[v].brier for v in common]),
        _loss_comparison([a.losses[v].log_loss - b.losses[v].log_loss for v in common]),
        sum(distances) / len(distances),
    )


def _total_variation(first: Mapping[str, float], second: Mapping[str, float]) -> float:
    """Half the L1 distance between two distributions over the same values."""
    return (
        sum(
            abs(first.get(value, 0.0) - second.get(value, 0.0))
            for value in first.keys() | second.keys()
        )
        / 2
    )


def _loss_comparison(differences: Sequence[float]) -> LossComparison:
    """The mean difference with its bootstrap interval, and the sign test."""
    draws = np.random.default_rng(BOOTSTRAP_SEED).choice(
        differences, size=(BOOTSTRAP_SAMPLES, len(differences))
    )
    low, high = np.percentile(draws.mean(axis=1), [2.5, 97.5])
    better = sum(difference < 0 for difference in differences)
    worse = sum(difference > 0 for difference in differences)
    return LossComparison(
        sum(differences) / len(differences),
        (float(low), float(high)),
        better,
        worse,
        mcnemar_exact(better, worse),
    )


def _off_the_grid(scores: list[ForecastScore], variables: dict[str, str]) -> list[str]:
    """Observed outcomes without a value on the first forecast's grid, as 'variable: label'."""
    if not scores:
        return []
    losses = scores[0].losses
    return [
        f"{variable}: {_actual_cell(scores, variable)}"
        for variable in variables
        if variable not in losses and _actual_cell(scores, variable) != NOT_OBSERVED
    ]


def _actual_cell(scores: list[ForecastScore], variable: str) -> str:
    for score in scores:
        loss = score.losses.get(variable)
        if loss is not None:
            return loss.actual
    return NOT_OBSERVED


def _mean(values: Iterable[float]) -> float | None:
    values = list(values)
    return sum(values) / len(values) if values else None
