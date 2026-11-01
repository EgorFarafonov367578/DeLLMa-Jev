"""Result tables of evaluated runs: for the terminal, or as Markdown for the research notes."""

from collections.abc import Sequence

import numpy as np
from rich.table import Table

from dellma.evaluation import RunEvaluation, VariantEvaluation
from dellma.methods import SINGLE_VARIANT

MISSING = "—"


def results_table(evaluations: Sequence[RunEvaluation]) -> Table:
    header, rows = _header(evaluations), _rows(evaluations)
    table = Table(*header, show_lines=False)
    for row in rows:
        table.add_row(*row)
    return table


def results_markdown(evaluations: Sequence[RunEvaluation]) -> str:
    header, rows = _header(evaluations), _rows(evaluations)
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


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


def _variant_row(evaluation: RunEvaluation, variant: VariantEvaluation, sizes: list[int]):
    jev = f" · {evaluation.jev}" if evaluation.jev else ""
    name = f"{evaluation.llm}{jev} · {evaluation.run}"
    if variant.variant != SINGLE_VARIANT:
        name += f"/{variant.variant}"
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


def _percent(value: float) -> str:
    return f"{value:.1f}"
