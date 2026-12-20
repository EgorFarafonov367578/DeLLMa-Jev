"""Whole experiments with a fake LLM: run, resume, evaluate."""

import asyncio

import numpy as np
import pytest

from dellma.config import ExperimentSpec, MissingJevError
from dellma.domain import Domain
from dellma.evaluation import evaluate_run
from dellma.forecasting import MissingArtifactError
from dellma.llm import InvalidAnswerError
from dellma.methods import build_method
from dellma.methods.dellma import DeLLMaRecord, JevScores
from dellma.methods.direct import DirectRecord
from dellma.problem import ProblemSelection
from dellma.runner import ExperimentRunner
from dellma.storage import RunDirectory

from .conftest import (
    FakeJevServer,
    FakeLLM,
    SoftJevServer,
    compose,
    load_forecast,
    plausible_answer,
)


def run_experiment(
    workspace,
    method,
    selection=ProblemSelection(),
    llm=None,
    artifacts_from=None,
    jevs=None,
    jev=None,
):
    spec = ExperimentSpec("agriculture-2021", "qwen3.7-flash", method, artifacts_from, jev)
    config = spec.compose(workspace)
    run = RunDirectory.of(workspace, config, spec.method)
    llm = llm or FakeLLM()
    runner = ExperimentRunner(workspace, config, run, selection, jevs)
    result = asyncio.run(runner.run(llm.factory))
    return run, result, llm


def test_zero_shot_run_is_recorded_and_evaluated(scratch):
    run, result, llm = run_experiment(scratch, "zero-shot", ProblemSelection(limit=3))
    assert result.elicited == 3
    assert llm.calls == [
        "apple-avocado/answer-0",
        "apple-grape/answer-0",
        "apple-grapefruit/answer-0",
    ]
    records = run.load_records(DirectRecord)
    assert records["apple-grape"].votes[0].decision == "Action 1. apple: 10 acres"
    evaluation = evaluate_run(scratch, run)
    assert (evaluation.finished_problems, evaluation.total_problems) == (3, 120)
    assert [outcome.chosen for outcome in evaluation.variants[0].outcomes] == [0, 0, 0]


def test_samples_do_not_depend_on_the_selected_problems(scratch, workspace):
    run, _, _ = run_experiment(scratch, "dellma", ProblemSelection(sizes=frozenset({3}), limit=2))
    config = compose(workspace, method="dellma")
    beliefs = load_forecast(workspace, config).beliefs
    method, rng = build_method(config.method), np.random.RandomState(config.seed)
    plans = {p.id: method.plan(p, beliefs, rng) for p in Domain(config.domain).problems()}
    records = run.load_records(DeLLMaRecord)
    assert list(records) == ["apple-avocado-grape", "apple-avocado-grapefruit"]
    for problem_id, record in records.items():
        assert record.plan == plans[problem_id]


def test_a_rerun_asks_only_about_unfinished_problems(scratch):
    def failing_for_grape(call_id, prompt, answer_type):
        if call_id.startswith("apple-grape/"):
            raise InvalidAnswerError("unparseable")
        return plausible_answer(call_id, prompt, answer_type)

    selection = ProblemSelection(limit=3)
    _, first, _ = run_experiment(scratch, "self-consistency", selection, FakeLLM(failing_for_grape))
    assert (first.elicited, first.failed) == (2, ["apple-grape"])
    _, second, llm = run_experiment(scratch, "self-consistency", selection)
    assert second.elicited == 1
    assert llm.calls == [f"apple-grape/answer-{index}" for index in range(5)]


def test_chain_of_thought_asks_three_questions_in_order(scratch):
    run, _, llm = run_experiment(scratch, "cot", ProblemSelection(limit=1))
    assert llm.calls == [
        "apple-avocado/factors",
        "apple-avocado/likelihoods",
        "apple-avocado/decision",
    ]
    assert evaluate_run(scratch, run).variants[0].overall.problems == 1


def test_cot_jev_lets_jev_decide_after_the_llms_reasoning(scratch, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    jev = FakeJevServer()
    run, _, llm = run_experiment(
        scratch, "cot-jev", ProblemSelection(limit=1), jevs=jev.client, jev="jev-1.13"
    )
    assert llm.calls == ["apple-avocado/factors", "apple-avocado/likelihoods"]
    (request,) = jev.requests
    assert "I'm a farmer in California" in request["state"]
    assert "unknown_factors:\n- description: uncertain\n  factor: weather" in request["state"]
    (question,) = request["questions"].values()
    assert question["type"] == "choice"
    (variant,) = evaluate_run(scratch, run).variants
    assert [outcome.chosen for outcome in variant.outcomes] == [0]


def test_dellma_variants_share_one_elicitation(scratch):
    run, _, llm = run_experiment(scratch, "dellma", ProblemSelection(limit=1))
    assert len(llm.calls) == 5  # 2 actions x 64 samples in minibatches of 32 every 24
    evaluation = evaluate_run(scratch, run)
    assert {variant.variant for variant in evaluation.variants} == {"pairs", "top1"}
    assert evaluation.diagnostics == {"rankings": 5, "invalid_rankings": 0}


def test_jev_can_order_the_pairs_instead_of_the_llm(scratch, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    jev = FakeJevServer()
    run, result, llm = run_experiment(
        scratch, "dellma-jev-utility", ProblemSelection(limit=1), jevs=jev.client, jev="jev-1.13"
    )
    assert result.elicited == 1
    assert llm.calls == []
    assert len(jev.requests) == 5
    first = jev.requests[0]
    assert first["model"] == "typesafe/jev-1.13"
    assert "I'm a farmer in California" in first["state"]
    assert len(first["questions"]) == 32
    assert all(question["type"] == "score" for question in first["questions"].values())

    (record,) = run.load_records(DeLLMaRecord).values()
    assert all(isinstance(ranking, JevScores) for ranking in record.rankings)
    evaluation = evaluate_run(scratch, run)
    for variant in evaluation.variants:
        assert [outcome.chosen for outcome in variant.outcomes] == [1]


def test_jev_zero_shot_picks_the_most_probable_action(scratch, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    jev = FakeJevServer()
    run, result, llm = run_experiment(
        scratch, "jev-zero-shot", ProblemSelection(limit=3), jevs=jev.client, jev="jev-1.13"
    )
    assert result.elicited == 3
    assert llm.calls == []
    assert len(jev.requests) == 3
    first = jev.requests[0]
    assert "I'm a farmer in California" in first["state"]
    (question,) = first["questions"].values()
    assert question["type"] == "choice"
    assert list(question["criteria"]) == [
        "Action 1. apple: 10 acres",
        "Action 2. avocado: 10 acres",
    ]

    (variant,) = evaluate_run(scratch, run).variants
    assert [outcome.chosen for outcome in variant.outcomes] == [0, 0, 0]


def test_jev_calls_are_replayed_from_the_transcript(scratch, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    jev = FakeJevServer()
    run, _, _ = run_experiment(
        scratch, "jev-zero-shot", ProblemSelection(limit=2), jevs=jev.client, jev="jev-1.13"
    )
    (run.path / "problems" / "apple-grape.json").unlink()
    run_experiment(
        scratch, "jev-zero-shot", ProblemSelection(limit=2), jevs=jev.client, jev="jev-1.13"
    )
    assert len(jev.requests) == 2
    assert run.has_record("apple-grape")
    assert evaluate_run(scratch, run).usage.calls == 2


def test_each_jev_gets_its_own_run_directory(scratch):
    def directory(jev):
        config = ExperimentSpec("agriculture-2021", "qwen3.7-flash", "jev-zero-shot", jev=jev)
        return RunDirectory.of(scratch, config.compose(scratch), "jev-zero-shot").path

    assert (
        directory("jev-1.13")
        == scratch.runs_dir / "agriculture-2021/qwen3.7-flash/jev-1.13/jev-zero-shot"
    )
    assert directory("jev-1.14").parent.name == "jev-1.14"
    with pytest.raises(MissingJevError, match=r"jev-1\.13, jev-1\.14"):
        directory(None)
    zero_shot = ExperimentSpec("agriculture-2021", "qwen3.7-flash", "zero-shot", jev="jev-1.13")
    assert zero_shot.compose(scratch).jev is None


def test_jev_scores_rank_pairs_by_descending_score():
    assert JevScores(scores=[0.5, 2.0, 0.5, 1.0]).rank == [2, 4, 1, 3]


def test_borrowed_artifacts_are_never_generated(scratch):
    with pytest.raises(MissingArtifactError, match="dellma forecast --llm deepseek-v3"):
        run_experiment(scratch, "dellma", ProblemSelection(limit=1), artifacts_from="deepseek-v3")


def test_a_control_forecast_runs_like_any_other_and_replays_jev(
    tmp_path, workspace_factory, monkeypatch
):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    # artifacts of its own: the controls must be made of this test's Jev forecast, not of the
    # project's cached one
    isolated = workspace_factory(tmp_path, shared=("configs", "data"))
    jev = SoftJevServer()
    rankings = []  # LLM calls per run: the first one also writes the summary and the forecast
    for method in ("dellma-jev-forecasting", "dellma-jev-oracle", "dellma-jev-shuffled"):
        run, result, llm = run_experiment(
            isolated, method, ProblemSelection(limit=1), jevs=jev.client, jev="jev-1.14"
        )
        assert (result.elicited, result.failed) == (1, [])
        rankings.append([call for call in llm.calls if "/rank-" in call])
        assert run.path.parent == isolated.runs_dir / "agriculture-2021/qwen3.7-flash/jev-1.14"
        evaluation = evaluate_run(isolated, run)
        assert evaluation.jev == "jev-1.14"
        assert [variant.variant for variant in evaluation.variants] == ["pairs", "top1"]
    assert [len(calls) for calls in rankings] == [5, 5, 5]  # 2 actions x 64 samples, 5 batches
    assert len(jev.requests) == 1  # the controls are made of the forecast Jev gave once
