"""DeLLMa with a fixed utility table: one decision per state forecast on the table of a
finished `dellma-uniform` run, without asking anything."""

import asyncio
import json
from pathlib import Path

import httpx2
import numpy as np
import pytest
from typer.testing import CliRunner

from dellma import cli
from dellma.answers import RankingAnswer
from dellma.beliefs import StateBeliefs
from dellma.config import ExperimentSpec, MissingJevError
from dellma.domain import Domain
from dellma.evaluation import evaluate_run
from dellma.forecasting import Forecaster
from dellma.jev import Jev, JevConfig
from dellma.methods.dellma import DeLLMaRecord
from dellma.methods.fixed_utility import (
    FixedUtilityError,
    FixedUtilityRecord,
    decisions,
    effective_sample_size,
    fixed_record,
)
from dellma.methods.utility import AggregationConfig
from dellma.runner import ExperimentRunner
from dellma.sampling import SamplingPlan, StateActionSample
from dellma.storage import RunDirectory
from dellma.transcript import Transcript

from .conftest import FakeLLM, compose

DOMAIN, LLM, JEV = "degree", "qwen3.7-flash", "jev-1.13"
PAIRS = AggregationConfig(comparisons="rank2pairs", alpha=1e-3)


class SoftJev:
    """routerai's decisions API giving the three options of a choice 60/30/10%, in order."""

    def __init__(self):
        self.requests: list[dict] = []

    def client(self, config: JevConfig, transcript: Transcript) -> Jev:
        return Jev(config, transcript, Path("missing.env"), httpx2.MockTransport(self.handle))

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        answers = {
            name: {
                "type": "choice",
                "choice": next(iter(question["criteria"])),
                "confidence": 0.6,
                "probabilities": dict(zip(question["criteria"], (0.6, 0.3, 0.1), strict=True)),
            }
            for name, question in body["questions"].items()
        }
        return httpx2.Response(
            200,
            json={
                "model": body["model"],
                "answers": answers,
                "usage": {"input_tokens": 1, "output_tokens": 0},
            },
        )


@pytest.fixture
def isolated(tmp_path, workspace_factory, monkeypatch):
    """A workspace with forecasting artifacts of its own: the fake LLM writes them in tmp,
    not into the project's `artifacts/`."""
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    return workspace_factory(tmp_path, shared=("configs", "data"))


def run(workspace, method, *, name=None, jevs=None, jev=None, artifacts_from=None):
    """Runs `method` on the test domain (one problem) with the fake LLM, under the preset's name."""
    config = ExperimentSpec(DOMAIN, LLM, method, artifacts_from, jev).compose(workspace)
    name = name or (Path(method).stem if method.endswith(".yaml") else method)
    directory = RunDirectory.of(workspace, config, name)
    fake = FakeLLM()
    result = asyncio.run(
        ExperimentRunner(workspace, config, directory, jevs=jevs).run(fake.factory)
    )
    return directory, result, fake


def fixed(workspace, **options):
    return run(
        workspace, "dellma-fixed-utility", **({"jevs": SoftJev().client, "jev": JEV} | options)
    )


def test_the_uniform_forecast_is_the_source_run_and_nothing_is_asked(isolated):
    source, _, _ = run(isolated, "dellma-uniform")
    jev = SoftJev()
    fixed_run, result, llm = run(isolated, "dellma-fixed-utility", jevs=jev.client, jev=JEV)

    assert (result.elicited, result.failed, llm.calls) == (1, [], [])
    (request,) = jev.requests  # the only question is Jev's state forecast
    assert request["model"] == "typesafe/jev-1.13"
    assert len(request["questions"]) == 8  # 2 shared variables, 3 per product
    assert fixed_run.path == isolated.runs_dir / DOMAIN / LLM / JEV / "dellma-fixed-utility"

    evaluation = evaluate_run(isolated, fixed_run)
    assert [variant.variant for variant in evaluation.variants] == [
        "uniform/pairs",
        "llm/pairs",
        "jev/pairs",
        "uniform/top1",
        "llm/top1",
        "jev/top1",
    ]
    assert evaluation.usage is None
    assert evaluation.diagnostics == {"rankings": 5, "invalid_rankings": 0}
    source_variants = {
        variant.variant: variant for variant in evaluate_run(isolated, source).variants
    }
    for aggregation in ("pairs", "top1"):
        again = next(v for v in evaluation.variants if v.variant == f"uniform/{aggregation}")
        assert [o.chosen for o in again.outcomes] == [
            o.chosen for o in source_variants[aggregation].outcomes
        ]
        assert again.outcomes[0].utilities == source_variants[aggregation].outcomes[0].utilities
    (effect,) = evaluation.analysis.problems.values()
    assert effect.effective_sample_size == {
        "uniform": 64.0,
        "llm": pytest.approx(25.412059),
        "jev": pytest.approx(6.195809),
    }
    assert effect.single_factor_changes == {
        "pairs": {"jev": ["programmer job stability"]},
        "top1": {
            "llm": ["government regulation"],
            "jev": ["government regulation", "journalist salary change"],
        },
    }

    _, again, _ = run(isolated, "dellma-fixed-utility", jevs=jev.client, jev=JEV)
    assert again.elicited == 0  # a finished run resumes without a question
    assert len(jev.requests) == 1


def test_the_forecasts_are_read_by_name(isolated):
    run(isolated, "dellma-uniform")
    config = compose(isolated, domain=DOMAIN, method="dellma")
    forecaster = Forecaster(isolated, config.domain, LLM)

    llm = asyncio.run(forecaster.beliefs("llm"))
    assert asyncio.run(forecaster.beliefs("llm")) == llm
    assert asyncio.run(forecaster.beliefs("uniform")) != llm
    with pytest.raises(ValueError, match="needs a Jev preset"):
        asyncio.run(forecaster.beliefs("jev"))
    with pytest.raises(ValueError, match="Unknown state forecast"):
        asyncio.run(forecaster.beliefs("noisy"))


def test_a_forecast_weighs_the_scenarios_and_so_decides():
    # Four pairs: 0 = (drought, action 0), 1 = (drought, action 1), 2 = (rain, action 0),
    # 3 = (rain, action 1). The rankings prefer 1 to 0 (drought favors action 1), 2 to 3 (rain
    # favors action 0), and link them into 2 > 1 > 0 > 3, so that with equal weights —
    # 0 + 2 against 1 + 3 — action 0 wins.
    rankings = [[2, 1], [1, 2], [2, 1], [1, 2]]
    record = FixedUtilityRecord(
        source=DeLLMaRecord(
            plan=SamplingPlan(
                samples=[
                    StateActionSample(state={"climate": "drought"}, action=0),
                    StateActionSample(state={"climate": "drought"}, action=1),
                    StateActionSample(state={"climate": "rain"}, action=0),
                    StateActionSample(state={"climate": "rain"}, action=1),
                ],
                batches=[[0, 1], [2, 3], [1, 2], [0, 3]],
            ),
            rankings=[
                RankingAnswer(decision=f"State-Action Pair {rank[0]}", rank=rank, explanation="")
                for rank in rankings
            ],
        ),
        aggregations={"pairs": PAIRS},
        marginals={
            "uniform": {"climate": {"drought": 0.5, "rain": 0.5}},
            "drought": {"climate": {"drought": 1.0, "rain": 0.0}},
            "rain": {"climate": {"drought": 0.0, "rain": 1.0}},
        },
    )

    decided, effect = decisions(record, n_actions=2)
    assert {name: decision.action for name, decision in decided.items()} == {
        "uniform/pairs": 0,
        "drought/pairs": 1,
        "rain/pairs": 0,
    }
    assert decided["drought/pairs"].utilities[1] > decided["drought/pairs"].utilities[0]
    assert effect.variables == ["climate"]
    assert effect.effective_sample_size == {"uniform": 2.0, "drought": 1.0, "rain": 1.0}
    # The forecast for the climate alone already turns the decision, the rainy one does not.
    assert effect.single_factor_changes == {"pairs": {"drought": ["climate"]}}


def test_effective_sample_size_is_how_many_samples_weigh():
    actions = np.array([0, 0, 0, 1, 1, 1])
    assert effective_sample_size(np.ones(6), actions) == 3.0
    assert effective_sample_size(np.array([1.0, 0.0, 0.0] * 2), actions) == 1.0
    assert effective_sample_size(np.array([0.5, 0.3, 0.2] * 2), actions) == pytest.approx(
        1 / (0.25 + 0.09 + 0.04)
    )


def _problem(workspace):
    """The one problem of the test domain."""
    domain = compose(workspace, domain=DOMAIN, method="dellma").domain
    (problem,) = Domain(domain).problems()
    return problem


def _one_sample_table(problem):
    """A source record of a single sample: the first value of every variable, action 0."""
    state = dict.fromkeys(problem.state_variables, "a")
    return DeLLMaRecord(
        plan=SamplingPlan(samples=[StateActionSample(state=state, action=0)], batches=[[0]]),
        rankings=[RankingAnswer(decision="State-Action Pair 1", rank=[1], explanation="")],
    )


def test_a_forecast_has_to_know_the_sampled_values(workspace):
    problem = _problem(workspace)
    other_values = StateBeliefs({v: {"c": 1.0} for v in problem.state_variables})
    with pytest.raises(FixedUtilityError, match="no value 'a' of state variable") as rejected:
        fixed_record(problem, _one_sample_table(problem), {}, {"llm": other_values}, "source")
    assert "regenerated after that run" in str(rejected.value)
    with pytest.raises(FixedUtilityError, match="llm forecast has no state variable"):
        fixed_record(problem, _one_sample_table(problem), {}, {"llm": StateBeliefs({})}, "source")


def test_a_forecast_that_rules_out_every_scenario_is_an_error(workspace):
    problem = _problem(workspace)
    ruled_out = StateBeliefs({v: {"a": 0.0, "b": 1.0} for v in problem.state_variables})
    with pytest.raises(FixedUtilityError, match="no probability to any scenario"):
        fixed_record(problem, _one_sample_table(problem), {}, {"jev": ruled_out}, "source")


def test_the_table_is_a_finished_uniform_run_of_the_same_experiment(isolated, tmp_path):
    with pytest.raises(FixedUtilityError, match="no run 'dellma-uniform'"):
        fixed(isolated)
    run(isolated, "dellma")
    of_llm_run = tmp_path / "of-llm-run.yaml"
    of_llm_run.write_text(
        "kind: dellma_fixed_utility\nfrom_run: dellma\nforecasts: [uniform, llm]\n"
    )
    with pytest.raises(FixedUtilityError, match="other than the uniform"):
        run(isolated, str(of_llm_run))

    config = compose(isolated, domain=DOMAIN, method="dellma-uniform")
    RunDirectory.of(isolated, config, "dellma-uniform").bind(config)  # bound, not elicited
    with pytest.raises(FixedUtilityError, match="not finished: 0 of 1"):
        fixed(isolated)
    run(isolated, "dellma-uniform")
    with pytest.raises(FixedUtilityError, match=r"artifacts of qwen3\.7-flash instead of deepseek"):
        fixed(isolated, name="borrowed", artifacts_from="deepseek-v3")


def test_a_regenerated_forecast_stops_the_run(isolated):
    run(isolated, "dellma-uniform")
    path = isolated.artifacts_dir(DOMAIN, LLM) / "state_beliefs.json"
    beliefs = json.loads(path.read_text())
    first = next(iter(beliefs))  # every variable is sampled by the test domain's problem
    beliefs[first] = {
        "very low" if value == "low" else value: belief for value, belief in beliefs[first].items()
    }
    path.write_text(json.dumps(beliefs))

    with pytest.raises(FixedUtilityError, match="The llm forecast has no value 'low'") as stopped:
        fixed(isolated)
    assert "regenerated after that run" in str(stopped.value)


@pytest.fixture
def command(isolated, monkeypatch):
    class FakeLLMs:
        def __init__(self, *args, **kwargs):
            self.llm = FakeLLM()

        def __call__(self, transcript):
            return self.llm

        async def aclose(self):
            pass

    monkeypatch.setattr(cli, "OpenAILLMs", FakeLLMs)
    runner = CliRunner()

    def invoke(*arguments: str) -> str:
        result = runner.invoke(cli.app, ["--workspace", str(isolated.root), *arguments])
        assert result.exit_code == 0, result.output
        return result.output

    return invoke


def test_the_cli_runs_and_reports_a_fixed_utility_run(command, isolated, tmp_path):
    preset = tmp_path / "fixed.yaml"
    preset.write_text(
        "kind: dellma_fixed_utility\nfrom_run: dellma-uniform\nforecasts: [uniform, llm]\n"
    )
    command("run", "-d", DOMAIN, "-l", LLM, "-m", "dellma-uniform")
    preview = command(
        "run",
        "-d",
        DOMAIN,
        "-l",
        LLM,
        "-m",
        str(preset),
        "--name",
        "dellma-fixed-utility",
        "--dry-run",
    )
    assert "1 problems to elicit (0 done), up to 0 calls" in " ".join(preview.split())
    command("run", "-d", DOMAIN, "-l", LLM, "-m", str(preset), "--name", "dellma-fixed-utility")

    report = command(
        "report", str(isolated.runs_dir / DOMAIN / LLM / "dellma-fixed-utility"), "--markdown"
    )
    assert "| qwen3.7-flash · dellma-fixed-utility/llm/pairs |" in report
    assert "### dellma-fixed-utility: action changed by the forecast" in report
    assert "| pairs | llm | uniform |" in report
    assert "### dellma-fixed-utility: effective sample size of the forecasts" in report
    assert "### dellma-fixed-utility: one factor at a time, pairs" in report


def test_the_jev_forecast_needs_a_jev_preset(workspace):
    spec = ExperimentSpec(DOMAIN, LLM, "dellma-fixed-utility")
    with pytest.raises(MissingJevError, match="choose a Jev"):
        spec.compose(workspace)
    config = ExperimentSpec(DOMAIN, LLM, "dellma-fixed-utility", jev=JEV).compose(workspace)
    assert config.jev.name == JEV
