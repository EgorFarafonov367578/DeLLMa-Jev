"""Runs made with the original code, imported and scored by the new evaluator, must give the same
utilities as the original evaluate_dellma.py (fixtures/legacy_metrics.json), and the same decision
wherever the decision is not a tie. Tied decisions depend on floating-point noise (e.g. BLAS thread
count): with the authors' Stocks settings almost every decision is such a tie.

Needs the gitignored folders results/, results_qwen/ and results_mistral/; skipped without them.
"""

import json

import pytest

from dellma.evaluation import evaluate_run
from dellma.legacy import Presets, find_legacy_runs, import_legacy_run

from .conftest import FIXTURES, PROJECT_ROOT

pytestmark = pytest.mark.legacy

EXPECTED = json.loads((FIXTURES / "legacy_metrics.json").read_text())
SOURCES = {
    "results_qwen": ("agriculture-2021", "qwen3.7-flash", Presets()),
    "results_mistral": ("agriculture-2021", "mistral-small-3.2", Presets()),
    "results": ("agriculture-2021", "gpt-4-1106-preview", Presets()),
    "results-stocks": (
        "stocks-2023-12",
        "gpt-4-1106-preview",
        Presets("dellma-stocks", "dellma-naive-stocks"),
    ),
}
VARIANTS = {
    "zero-shot": ("zero-shot", "default"),
    "cot": ("cot", "default"),
    "self-consistency": ("self-consistency", "default"),
    "pairs": ("{dellma}", "pairs"),
    "top1": ("{dellma}", "top1"),
    "naive": ("{naive}", "pairs"),
    "pairs-s4-q25": ("{dellma}+sampling.samples_per_action=4", "pairs"),
    "pairs-s8-q25": ("{dellma}+sampling.samples_per_action=8", "pairs"),
    "pairs-s16-q0": ("{dellma}+sampling.samples_per_action=16+sampling.overlap=0.0", "pairs"),
    "pairs-s16-q25": ("{dellma}+sampling.samples_per_action=16", "pairs"),
    "pairs-s16-q50": ("{dellma}+sampling.samples_per_action=16+sampling.overlap=0.5", "pairs"),
    "pairs-s16-q75": ("{dellma}+sampling.samples_per_action=16+sampling.overlap=0.75", "pairs"),
    "pairs-s32-q25": ("{dellma}+sampling.samples_per_action=32", "pairs"),
}


@pytest.fixture(scope="module", params=list(SOURCES))
def imported(request, tmp_path_factory, workspace_factory):
    folder = request.param.removesuffix("-stocks")
    if not (PROJECT_ROOT / folder).exists():
        pytest.skip(f"{folder}/ is not available")
    domain, llm, presets = SOURCES[request.param]
    scratch = workspace_factory(tmp_path_factory.mktemp(request.param))
    evaluations = {}
    for legacy in find_legacy_runs(PROJECT_ROOT / folder, domain, llm, presets):
        run = import_legacy_run(scratch, legacy)
        evaluations[run.name] = evaluate_run(scratch, run)
    prefix = f"{folder}/{domain.split('-')[0]}/"
    expected = {
        key.removeprefix(prefix): runs for key, runs in EXPECTED.items() if key.startswith(prefix)
    }
    return expected, evaluations, presets


def test_every_decision_matches_the_original_evaluator(imported):
    expected_runs, evaluations, presets = imported
    assert expected_runs
    for key, expected in expected_runs.items():
        run_template, variant_name = VARIANTS[key]
        run_name = run_template.format(dellma=presets.dellma, naive=presets.naive)
        variant = next(v for v in evaluations[run_name].variants if v.variant == variant_name)
        outcomes = {outcome.problem_id: outcome for outcome in variant.outcomes}
        assert outcomes.keys() == expected["problems"].keys(), key
        for problem_id, original in expected["problems"].items():
            outcome = outcomes[problem_id]
            assert outcome.utilities == pytest.approx(original["utilities"], rel=1e-9, abs=1e-12)
            assert outcome.optimal == original["optimal"]
            if not outcome.tied:
                assert outcome.chosen == original["prediction"], (key, problem_id)
        if variant.overall.ties == 0:
            assert variant.overall.accuracy == pytest.approx(expected["summary"]["accuracy"])
            assert variant.overall.normalized_utility == pytest.approx(
                expected["summary"]["normalized_utility"]
            )
