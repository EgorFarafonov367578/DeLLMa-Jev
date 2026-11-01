import asyncio

import pytest

from dellma.domain import Domain
from dellma.forecasting import ArtifactStore, Forecaster, MissingArtifactError

from .conftest import FakeJevServer, FakeLLM, compose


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
    jev = server.client("typesafe/jev-test")
    forecaster = Forecaster(empty_artifacts, config.domain, config.llm.name, FakeLLM().factory, jev)
    assert len(forecaster.missing(with_beliefs=True, jev_model="typesafe/jev-test")) == 3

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
    assert forecaster.missing(with_beliefs=True, jev_model="typesafe/jev-test") == []
    assert (
        empty_artifacts.artifacts_dir(config.domain.name, config.llm.name)
        / "state_beliefs.typesafe_jev-test.json"
    ).exists()
