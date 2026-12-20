import asyncio
from functools import partial

import pytest

from dellma.domain import Domain
from dellma.forecasting import (
    ArtifactStore,
    ForecastControl,
    Forecaster,
    MissingArtifactError,
)
from dellma.transcript import Transcript

from .conftest import (
    TEST_JEV,
    FakeJevServer,
    FakeLLM,
    SoftJevServer,
    compose,
    plausible_answer,
)


@pytest.fixture
def empty_artifacts(tmp_path, workspace_factory):
    return workspace_factory(tmp_path, shared=("configs", "data"))


def test_missing_artifacts_are_generated_once(empty_artifacts):
    config = compose(empty_artifacts)
    llm = FakeLLM()
    forecaster = Forecaster(empty_artifacts, config.domain, config.llm.name, llm.factory)
    assert len(forecaster.missing(with_beliefs=True)) == 2
    forecast = asyncio.run(forecaster.forecast(with_beliefs=True))
    assert llm.calls == ["report-summary", "state-beliefs-0"]
    variables = Domain(config.domain).full_problem().state_variables
    assert list(forecast.beliefs.root) == list(variables)

    reloaded = Forecaster(empty_artifacts, config.domain, config.llm.name)
    assert reloaded.missing(with_beliefs=True) == []
    assert asyncio.run(reloaded.forecast(with_beliefs=True)).beliefs == forecast.beliefs


def test_stock_context_needs_no_summary(empty_artifacts):
    config = compose(empty_artifacts, domain="stocks-2023-12")
    forecaster = Forecaster(empty_artifacts, config.domain, config.llm.name)
    assert [path.name for path in forecaster.missing(with_beliefs=True)] == ["state_beliefs.json"]
    with pytest.raises(MissingArtifactError):
        asyncio.run(forecaster.forecast(with_beliefs=True))


def test_jev_gives_the_probabilities_of_the_llms_values(empty_artifacts, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    config = compose(empty_artifacts)
    server = FakeJevServer()
    jevs = partial(server.client, TEST_JEV)
    forecaster = Forecaster(
        empty_artifacts, config.domain, config.llm.name, FakeLLM().factory, jevs
    )
    assert len(forecaster.missing(with_beliefs=True, jev="jev-test")) == 3

    beliefs = asyncio.run(forecaster.forecast(with_beliefs=True)).beliefs
    verbal = ArtifactStore.of(empty_artifacts, config.domain.name, config.llm.name).load_beliefs()
    assert list(beliefs.root) == list(verbal.root)
    for variable, values in verbal.root.items():
        assert list(beliefs.root[variable]) == list(values)
        assert list(beliefs.root[variable].values()) == [1.0, 0.0, 0.0]
    (request,) = server.requests
    assert request["model"] == "typesafe/jev-test"
    assert len(request["questions"]) == len(verbal.root)

    asyncio.run(forecaster.forecast(with_beliefs=True))
    assert len(server.requests) == 1
    assert forecaster.missing(with_beliefs=True, jev="jev-test") == []
    artifacts = empty_artifacts.artifacts_dir(config.domain.name, config.llm.name)
    assert (artifacts / "state_beliefs.jev-test.json").exists()
    logged = Transcript(artifacts / "transcript.jsonl").answered("state-probabilities/jev-test")
    assert logged.answer == beliefs.model_dump()


def controlled_forecaster(workspace):
    """A forecaster whose Jev answers 60/30/10 over the fake LLM's low/same/high values."""
    config = compose(workspace)
    server = SoftJevServer()
    forecaster = Forecaster(
        workspace,
        config.domain,
        config.llm.name,
        FakeLLM().factory,
        partial(server.client, TEST_JEV),
    )
    return config, server, forecaster


def test_the_oracle_gives_the_realized_value_the_largest_probability(empty_artifacts, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    config, server, forecaster = controlled_forecaster(empty_artifacts)
    control = ForecastControl(kind="oracle")
    missing = forecaster.missing(with_beliefs=True, jev=TEST_JEV.name, control=control)
    assert [path.name for path in missing] == [
        "report_summary.json",
        "state_beliefs.json",
        "state_beliefs.jev-test.json",
        "state_beliefs.jev-test.oracle.json",
    ]

    oracle = asyncio.run(forecaster.forecast(with_beliefs=True, control=control)).beliefs
    assert forecaster.missing(with_beliefs=True, jev=TEST_JEV.name, control=control) == []
    assert len(server.requests) == 1  # the oracle is made of Jev's probabilities
    artifacts = empty_artifacts.artifacts_dir(config.domain.name, config.llm.name)
    assert (artifacts / "state_beliefs.jev-test.oracle.json").exists()
    # +23.0% is an increase: `high` and Jev's favorite `low` exchange probabilities; -5.3% is a
    # decrease, so Jev's favorite `low` is the realized value and nothing moves
    assert oracle.root["apple price change"] == {"low": 0.1, "same": 0.3, "high": 0.6}
    assert oracle.root["apple yield change"] == {"low": 0.6, "same": 0.3, "high": 0.1}
    assert oracle.root["climate condition"] == {
        "low": 0.6,
        "same": 0.3,
        "high": 0.1,
    }  # not observed
    # Jev's own forecast is untouched
    jev = asyncio.run(forecaster.forecast(with_beliefs=True)).beliefs
    assert jev.root["apple price change"] == {"low": 0.6, "same": 0.3, "high": 0.1}


def test_shuffling_keeps_jevs_probabilities_on_every_variable(empty_artifacts, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    config, server, forecaster = controlled_forecaster(empty_artifacts)
    jev = asyncio.run(forecaster.forecast(with_beliefs=True)).beliefs
    first = asyncio.run(
        forecaster.forecast(with_beliefs=True, control=ForecastControl(kind="shuffled", draw=1))
    ).beliefs
    second = asyncio.run(
        forecaster.forecast(with_beliefs=True, control=ForecastControl(kind="shuffled", draw=2))
    ).beliefs
    assert len(server.requests) == 1
    for variable, values in jev.root.items():
        assert list(first.root[variable]) == list(values)
        assert sorted(first.root[variable].values()) == sorted(values.values())
        assert sorted(second.root[variable].values()) == sorted(values.values())
    assert any(first.root[variable] != values for variable, values in jev.root.items())
    assert any(second.root[variable] != values for variable, values in jev.root.items())
    assert first != second
    artifacts = empty_artifacts.artifacts_dir(config.domain.name, config.llm.name)
    assert (artifacts / "state_beliefs.jev-test.shuffled-1.json").exists()
    assert (artifacts / "state_beliefs.jev-test.shuffled-2.json").exists()


def test_a_fixed_grid_is_given_to_the_llm_and_kept(empty_artifacts):
    config = compose(empty_artifacts, domain="agriculture-2021-grid")
    prompts: list[str] = []

    def answer(call_id, prompt, answer_type):
        prompts.append(prompt.user)
        return plausible_answer(call_id, prompt, answer_type)

    forecaster = Forecaster(
        empty_artifacts, config.domain, config.llm.name, FakeLLM(answer).factory
    )
    beliefs = asyncio.run(forecaster.forecast(with_beliefs=True, uniform=True)).beliefs
    grid = ["decrease (more than 5%)", "stable (within 5%)", "increase (more than 5%)"]
    for variable, values in beliefs.root.items():
        # the price and yield changes take the experimenter's values; the shared factors are
        # still enumerated by the LLM
        assert list(values) == (grid if variable.endswith(" change") else ["low", "same", "high"])
    assert "The values of the following state variables are given" in prompts[-1]
    assert "- apple price change: " + "; ".join(grid) in prompts[-1]
