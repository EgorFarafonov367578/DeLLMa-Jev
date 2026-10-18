import asyncio

import pytest

from dellma.domain import Domain
from dellma.forecasting import Forecaster, MissingArtifactError

from .conftest import FakeLLM, compose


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
