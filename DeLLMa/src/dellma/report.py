"""Result tables of evaluated runs: for the terminal, or as Markdown for the research notes."""

from collections import Counter
from collections.abc import Mapping, Sequence

import numpy as np
from rich.table import Table

from dellma.evaluation import ProblemOutcome, RunEvaluation, VariantEvaluation
from dellma.methods import SINGLE_VARIANT

MISSING = "—"
AGAINST = (("llm", "uniform"), ("jev", "uniform"), ("jev", "llm"))
"""The forecasts a run with a fixed utility table compares, as (forecast, against)."""
TOP_FACTORS = 5

type TableData = tuple[str, list[str], list[list[str]]]
"""A table's title, header and rows."""


def results_table(evaluations: Sequence[RunEvaluation]) -> Table:
    header, rows = _header(evaluations), _rows(evaluations)
    table = Table(*header, show_lines=False)
    for row in rows:
        table.add_row(*row)
    return table


def results_markdown(evaluations: Sequence[RunEvaluation]) -> str:
    return "\n".join(markdown_table(_header(evaluations), _rows(evaluations)))


def analysis_tables(evaluation: RunEvaluation) -> list[TableData]:
    """What a run shows beyond its scores: none for most methods, and for one with a fixed
    utility table how its decisions depend on the forecast."""
    if evaluation.analysis is None:
        return []
    aggregations = _aggregations(evaluation)
    return [
        (f"{evaluation.run}: action changed by the forecast", *_action_changes(evaluation)),
        (f"{evaluation.run}: effective sample size of the forecasts", *_sample_sizes(evaluation)),
        *(
            (
                f"{evaluation.run}: one factor at a time, {aggregation}",
                *_single_factors(evaluation, aggregation),
            )
            for aggregation in aggregations
        ),
    ]


def analysis_table(title: str, header: list[str], rows: list[list[str]]) -> Table:
    table = Table(*header, title=title)
    for row in rows:
        table.add_row(*row)
    return table


def analysis_markdown(title: str, header: list[str], rows: list[list[str]]) -> str:
    return "\n".join([f"### {title}", "", *markdown_table(header, rows)])


def markdown_table(header: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(line) + " |" for line in [header, ["---"] * len(header), *rows]]


def _sizes(evaluations: Sequence[RunEvaluation]) -> list[int]:
    return sorted({size for e in evaluations for v in e.variants for size in v.by_size})


def _header(evaluations: Sequence[RunEvaluation]) -> list[str]:
    sizes = [str(size) for size in _sizes(evaluations)]
    return [
        "Run",
        *sizes,
        "All",
        "Norm. utility",
        "Ties",
        "Problems",
        "Invalid rankings",
        "Calls",
        "Cost",
    ]


def _rows(evaluations: Sequence[RunEvaluation]) -> list[list[str]]:
    sizes = _sizes(evaluations)
    rows = [
        _variant_row(evaluation, variant, sizes)
        for evaluation in evaluations
        for variant in evaluation.variants
    ]
    if evaluations and evaluations[0].variants:
        rows.append(_random_choice_row(evaluations[0].variants[0], sizes))
    return rows


def variant_name(evaluation: RunEvaluation, variant: str = SINGLE_VARIANT) -> str:
    """A run's row in a table: `llm · jev · run`, and the variant unless there is only one."""
    jev = f" · {evaluation.jev}" if evaluation.jev else ""
    name = f"{evaluation.llm}{jev} · {evaluation.run}"
    return name if variant == SINGLE_VARIANT else f"{name}/{variant}"


def _variant_row(evaluation: RunEvaluation, variant: VariantEvaluation, sizes: list[int]):
    name = variant_name(evaluation, variant.variant)
    by_size = [
        _percent(variant.by_size[s].accuracy) if s in variant.by_size else MISSING for s in sizes
    ]
    usage = evaluation.usage
    return [
        name,
        *by_size,
        _percent(variant.overall.accuracy),
        _percent(variant.overall.normalized_utility),
        str(variant.overall.ties),
        f"{evaluation.finished_problems}/{evaluation.total_problems}",
        _invalid_rankings(evaluation),
        str(usage.calls) if usage else MISSING,
        f"{usage.cost:.2f}" if usage else MISSING,
    ]


def _random_choice_row(variant: VariantEvaluation, sizes: list[int]) -> list[str]:
    """Expected accuracy of a uniformly random action on the same problems."""
    overall = np.mean([100 / outcome.size for outcome in variant.outcomes])
    return [
        "random choice",
        *(_percent(100 / size) for size in sizes),
        _percent(overall),
        *[MISSING] * 6,
    ]


def _invalid_rankings(evaluation: RunEvaluation) -> str:
    if "rankings" not in evaluation.diagnostics:
        return MISSING
    return f"{evaluation.diagnostics['invalid_rankings']}/{evaluation.diagnostics['rankings']}"


def _action_changes(evaluation: RunEvaluation) -> tuple[list[str], list[list[str]]]:
    """Per aggregation: on how many problems two forecasts decide differently with the utility
    table fixed, and how each of them fares on those problems."""
    scored = _scored(evaluation)
    rows = []
    for aggregation in _aggregations(evaluation):
        for forecast, against in AGAINST:
            under, versus = (scored.get(f"{name}/{aggregation}") for name in (forecast, against))
            if under is None or versus is None:
                continue
            changed = [
                problem_id
                for problem_id, outcome in under.items()
                if outcome.chosen != versus[problem_id].chosen
            ]
            rows.append(
                [
                    aggregation,
                    forecast,
                    against,
                    _of(len(changed), len(under)),
                    f"{_correct(under, changed)} / {_correct(versus, changed)}",
                    f"{_mean_utility(under, changed)} / {_mean_utility(versus, changed)}",
                ]
            )
    header = [
        "Aggregation",
        "Forecast",
        "Against",
        "Action changed",
        "Correct on changed",
        "Norm. utility on changed",
    ]
    return header, rows


def _sample_sizes(evaluation: RunEvaluation) -> tuple[list[str], list[list[str]]]:
    """Over the problems: how many scenarios effectively weigh in each forecast's decisions."""
    effects = list(evaluation.analysis.problems.values())
    rows = [
        [
            forecast,
            *(
                f"{statistic([effect.effective_sample_size[forecast] for effect in effects]):.1f}"
                for statistic in (np.median, min, max)
            ),
        ]
        for forecast in _forecasts(evaluation)
    ]
    return ["Forecast", "Median", "Min", "Max"], rows


def _single_factors(
    evaluation: RunEvaluation, aggregation: str
) -> tuple[list[str], list[list[str]]]:
    """Per forecast: the problems where the probabilities of one state variable alone (the
    others uniform) change the action, and the variables that do it most often."""
    effects = list(evaluation.analysis.problems.values())
    rows = []
    for forecast in _forecasts(evaluation):
        if forecast == "uniform":
            continue
        changes = [
            effect.single_factor_changes.get(aggregation, {}).get(forecast, [])
            for effect in effects
        ]
        changed_in, present_in = Counter(), Counter()
        for effect, variables in zip(effects, changes, strict=True):
            changed_in.update(variables)
            present_in.update(effect.variables)
        most_often = sorted(changed_in, key=lambda variable: (-changed_in[variable], variable))
        rows.append(
            [
                forecast,
                _of(sum(bool(variables) for variables in changes), len(changes)),
                ", ".join(
                    f"{variable} {_of(changed_in[variable], present_in[variable])}"
                    for variable in most_often[:TOP_FACTORS]
                )
                or MISSING,
            ]
        )
    header = ["Forecast", "Problems changed", "Factors that most often change the action"]
    return header, rows


def _forecasts(evaluation: RunEvaluation) -> list[str]:
    """The forecasts of the variants of a fixed-utility run (`uniform/pairs`, ...), in order."""
    return list(dict.fromkeys(variant.variant.split("/")[0] for variant in evaluation.variants))


def _aggregations(evaluation: RunEvaluation) -> list[str]:
    return list(dict.fromkeys(variant.variant.split("/")[1] for variant in evaluation.variants))


def _scored(evaluation: RunEvaluation) -> dict[str, dict[str, ProblemOutcome]]:
    return {
        variant.variant: {outcome.problem_id: outcome for outcome in variant.outcomes}
        for variant in evaluation.variants
    }


def _correct(outcomes: Mapping[str, ProblemOutcome], problem_ids: Sequence[str]) -> int:
    return sum(outcomes[problem_id].correct for problem_id in problem_ids)


def _mean_utility(outcomes: Mapping[str, ProblemOutcome], problem_ids: Sequence[str]) -> str:
    if not problem_ids:
        return MISSING
    return _percent(
        float(np.mean([outcomes[problem_id].normalized_utility for problem_id in problem_ids]))
    )


def _of(part: int, whole: int) -> str:
    return f"{part}/{whole}"


def _percent(value: float) -> str:
    return f"{value:.1f}"
