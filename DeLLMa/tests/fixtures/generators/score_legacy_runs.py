"""Scores the legacy runs with the ORIGINAL evaluate_dellma.py (commit 5217db6)
-> fixtures/legacy_metrics.json.

Must run inside an export of that commit with the result folders results/, results_qwen/ and
results_mistral/ linked into it; see fixtures/README.md. Bradley-Terry settings are those of the
authors' results.sh; the overlap ablations use the Pairs settings.

    python score_legacy_runs.py OUT_FILE
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, os.getcwd())
from agent.agent import PreferenceConfig
from evaluate_dellma import (
    get_agriculture_optimal_action,
    get_stock_optimal_action,
    predict_one_sample,
)
from utils.data_utils import get_combinations

ABLATIONS = [(4, 0.25), (8, 0.25), (16, 0.0), (16, 0.25), (16, 0.5), (16, 0.75), (32, 0.25)]
STOCK_BT = dict(softmax_mode="action", alpha=2e-8)


def stocks_view(root: Path) -> str:
    """The original evaluator reads <root>/stocks/dellma/... with upper-case problem folders,
    while the authors' stock results are in results/stocks/dmuu/ with lower-case folders."""
    source = Path("results/stocks").resolve()
    for method in ["zero-shot", "cot", "self-consistency"]:
        (root / "stocks").mkdir(parents=True, exist_ok=True)
        os.symlink(source / method, root / "stocks" / method)
    minibatch = [f"rank-minibatch/{p.name}" for p in (source / "dmuu/rank-minibatch").iterdir()]
    for sub in ["rank", *minibatch]:
        target = root / "stocks/dellma" / sub
        target.mkdir(parents=True, exist_ok=True)
        for problem in (source / "dmuu" / sub).iterdir():
            os.symlink(problem, target / problem.name.upper())
    return str(root)


def score(
    agent,
    results_path,
    mode,
    sample_size=16,
    overlap=0.25,
    alpha=0.01,
    bt="pairwise",
    softmax_mode="full",
    temperature=1.0,
):
    config = PreferenceConfig(
        pref_enum_mode=mode, sample_size=sample_size, minibatch_size=32, overlap_pct=overlap
    )
    problems = {}
    for choices in get_combinations(agent, source_year="2021"):
        prediction, utilities = predict_one_sample(
            choices=choices,
            preference_config=config,
            agent_name=agent,
            alpha=alpha,
            mode=bt,
            softmax_mode=softmax_mode,
            temperature=temperature,
            year="2021",
            results_path=results_path,
        )
        if agent == "farmer":
            optimal, best, chosen = get_agriculture_optimal_action(choices, prediction, "2021")
        else:
            optimal, best, chosen = get_stock_optimal_action(choices, prediction)
        problems["-".join(choices).lower()] = {
            "prediction": int(prediction),
            "optimal": int(optimal),
            "utilities": [float(u) for u in utilities],
            "normalized_utility": float(chosen / best * 100),
        }
    return {
        "summary": summarize(problems.values()),
        "by_size": by_size(problems),
        "problems": problems,
    }


def summarize(results) -> dict:
    results = list(results)
    return {
        "accuracy": float(np.mean([r["prediction"] == r["optimal"] for r in results]) * 100),
        "normalized_utility": float(np.mean([r["normalized_utility"] for r in results])),
    }


def by_size(problems: dict) -> dict:
    sizes = sorted({len(problem.split("-")) for problem in problems})
    groups = {size: [r for p, r in problems.items() if len(p.split("-")) == size] for size in sizes}
    return {size: {"n": len(group), **summarize(group)} for size, group in groups.items()}


def agriculture(root: str) -> dict:
    runs = {}
    for method in ["zero-shot", "cot", "self-consistency"]:
        if Path(root, "agriculture/2021", method).exists():
            runs[f"{root}/agriculture/{method}"] = score("farmer", root, method)
    pairs_dir = (
        "agriculture/2021/dellma/rank-minibatch/sample_size=64_minibatch_size=32_overlap_pct=25"
    )
    if Path(root, pairs_dir).exists():
        runs[f"{root}/agriculture/pairs"] = score("farmer", root, "rank-minibatch", 64, 0.25, 2e-3)
        runs[f"{root}/agriculture/top1"] = score(
            "farmer", root, "rank-minibatch", 64, 0.25, 1e-3, "top1"
        )
    return runs


def authors_extras(view: str) -> dict:
    runs = {"results/agriculture/naive": score("farmer", "results", "rank", 50, alpha=1e-3)}
    for samples, overlap in ABLATIONS:
        key = f"results/agriculture/pairs-s{samples}-q{int(overlap * 100)}"
        runs[key] = score("farmer", "results", "rank-minibatch", samples, overlap, 2e-3)
    for method in ["zero-shot", "cot", "self-consistency"]:
        runs[f"results/stocks/{method}"] = score("trader", view, method)
    runs["results/stocks/pairs"] = score(
        "trader", view, "rank-minibatch", 64, 0.5, temperature=0.1, **STOCK_BT
    )
    runs["results/stocks/top1"] = score(
        "trader", view, "rank-minibatch", 64, 0.5, bt="top1", temperature=0.1, **STOCK_BT
    )
    runs["results/stocks/naive"] = score("trader", view, "rank", 50, **STOCK_BT)
    return runs


def main(out: Path) -> None:
    runs = {}
    for root in ["results_qwen", "results_mistral", "results"]:
        runs |= agriculture(root)
    with tempfile.TemporaryDirectory() as view:
        runs |= authors_extras(stocks_view(Path(view)))
    out.write_text(json.dumps(runs, separators=(",", ":")))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
