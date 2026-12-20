import asyncio
import math
from functools import partial

import pytest
from typer.testing import CliRunner

from dellma import cli
from dellma.forecast_table import (
    ForecastRow,
    ForecastScore,
    VariableLoss,
    confidence,
    forecast_comparisons,
    forecast_losses,
    forecast_table,
    markdown_forecast_table,
    plot_forecast_table,
)
from dellma.forecasting import Forecaster

from .conftest import TEST_JEV, FakeJevServer, FakeLLM, compose


def test_forecast_table_reads_cached_forecasts_and_real_outcomes(
    tmp_path, workspace_factory, monkeypatch
):
    empty_artifacts = workspace_factory(tmp_path, shared=("configs", "data"))
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    config = compose(empty_artifacts)
    llm_forecaster = Forecaster(empty_artifacts, config.domain, config.llm.name, FakeLLM().factory)
    asyncio.run(llm_forecaster.forecast(with_beliefs=True, uniform=True))

    server = FakeJevServer()
    jev_forecaster = Forecaster(
        empty_artifacts,
        config.domain,
        config.llm.name,
        FakeLLM().factory,
        partial(server.client, TEST_JEV),
    )
    asyncio.run(jev_forecaster.forecast(with_beliefs=True))

    loaded = forecast_table(
        empty_artifacts,
        config.domain.name,
        config.llm.name,
        "apple-avocado",
        jev_name=TEST_JEV.name,
    )
    table = markdown_forecast_table(loaded)
    assert "| LLM (qwen3.7-flash) |" in table
    assert "### Paired differences between forecasts" in table
    assert f"| Jev ({TEST_JEV.name}) |" in table
    assert "| Uniform |" in table
    assert "| Actual | not observed | not observed |" in table
    assert "+23.0% (increase)" in table  # apple price, CA-2021 -> CA-2022
    assert set(loaded.actual.probabilities["apple price change"].values()) == {0.0, 1.0}
    assert loaded.actual.probabilities["apple price change"]["high"] == 1.0

    image = tmp_path / "forecasts.png"
    plot_forecast_table(loaded, image)
    assert image.read_bytes().startswith(b"\x89PNG")

    scores = {score.name: score for score in forecast_losses(loaded)}
    llm = scores["LLM (qwen3.7-flash)"]
    jev = scores[f"Jev ({TEST_JEV.name})"]
    uniform = scores["Uniform"]
    observed = {
        "apple price change",
        "apple yield change",
        "avocado price change",
        "avocado yield change",
    }
    assert set(llm.losses) == set(jev.losses) == set(uniform.losses) == observed
    # The fake forecasts put their argmax on `low` everywhere, so only apple yield (-5.3%)
    # is a hit; the uniform forecast's argmax is tied on every variable.
    assert llm.hits == jev.hits == 1
    assert uniform.hits == 0
    assert llm.ties == jev.ties == 0
    assert uniform.ties == 4
    # The fake LLM says low/same/high = likely/somewhat likely/unlikely -> 5/11, 4/11, 2/11;
    # the actual categories are high, low, high, same (Brier terms 122, 56, 122, 78 over 121).
    assert llm.brier == pytest.approx((122 + 56 + 122 + 78) / 121 / 4)
    assert llm.log_loss == pytest.approx(
        (math.log(11 / 2) + math.log(11 / 5) + math.log(11 / 2) + math.log(11 / 4)) / 4
    )
    assert llm.probability_of_actual == pytest.approx(13 / 44)
    # The fake Jev is certain of its first option (`low`): perfect on one variable, and a
    # clipped zero on the three others.
    assert jev.brier == pytest.approx(1.5)
    assert jev.log_loss == pytest.approx(-math.log(1e-15) * 3 / 4)
    assert jev.probability_of_actual == pytest.approx(0.25)
    assert uniform.brier == pytest.approx(2 / 3)
    assert uniform.log_loss == pytest.approx(math.log(3))
    assert uniform.probability_of_actual == pytest.approx(1 / 3)
    assert "| Uniform | 4 | 0/4 (0%) | 4 | 0.667 | 1.099 | 33.3% |" in table
    assert "| apple yield change | 45.5% ✓ | 100.0% ✓ | 33.3% ≈ | -5.3% (decrease) |" in table


@pytest.mark.parametrize(
    ("domain_name", "band", "apple_yield", "stable_count"),
    [
        ("agriculture-2021-grid", 0.05, "decrease (more than 5%)", 2),
        ("agriculture-2021-grid10", 0.1, "stable (within 10%)", 6),
    ],
)
def test_the_domain_fixes_the_grid_and_what_is_stable(
    tmp_path, workspace_factory, domain_name, band, apple_yield, stable_count
):
    empty_artifacts = workspace_factory(tmp_path, shared=("configs", "data"))
    config = compose(empty_artifacts, domain=domain_name)
    asyncio.run(
        Forecaster(empty_artifacts, config.domain, config.llm.name, FakeLLM().factory).forecast(
            with_beliefs=True, uniform=True
        )
    )
    loaded = forecast_table(empty_artifacts, domain_name, config.llm.name, None)
    assert loaded.context["stable_band"] == band  # the domain's, no option needed
    table = markdown_forecast_table(loaded)
    assert "| LLM (qwen3.7-flash) |" in table and "| Uniform |" in table
    grid = [
        f"{direction} ({word} {band:.0%})"
        for direction, word in (
            ("decrease", "more than"),
            ("stable", "within"),
            ("increase", "more than"),
        )
    ]
    assert loaded.actual.probabilities["apple yield change"] == dict.fromkeys(grid, 0.0) | {
        apple_yield: 1.0
    }
    category = apple_yield.split()[0]
    actual_row = "| Actual | not observed | not observed | +23.0% (increase) | -5.3% ("
    assert actual_row + category + ")" in table
    scores = {score.name: score for score in forecast_losses(loaded)}
    assert scores["Uniform"].observed == 14
    assert (
        sum(loss.actual.endswith("(stable)") for loss in scores["Uniform"].losses.values())
        == stable_count
    )
    assert "| Uniform | 14 | 0/14 (0%) | 14 | 0.667 | 1.099 | 33.3% |" in table


def test_forecasts_are_compared_on_the_variables_both_are_scored_on():
    def score(name: str, briers: dict[str, float]) -> ForecastScore:
        return ForecastScore(
            name,
            {
                variable: VariableLoss(
                    actual="+1.0% (increase)",
                    probability_of_actual=1 - brier,
                    top1=False,
                    tied=False,
                    brier=brier,
                    log_loss=2 * brier,
                )
                for variable, brier in briers.items()
            },
        )

    a = score("a", {"x": 0.2, "y": 0.4, "z": 0.6})
    b = score("b", {"x": 0.5, "y": 0.4, "w": 0.1})
    rows = [
        ForecastRow("a", {"x": {"up": 0.8, "down": 0.2}, "y": {"up": 0.6, "down": 0.4}}),
        ForecastRow(
            "b",
            {
                "x": {"up": 0.5, "down": 0.5},
                "y": {"up": 0.6, "down": 0.4},
                "w": {"up": 0.9, "down": 0.1},
            },
        ),
    ]
    assert forecast_comparisons([a], rows) == []
    (comparison,) = forecast_comparisons([a, b], rows)
    assert comparison.variables == 2  # x and y: z and w are scored for one forecast only
    assert comparison.brier.difference == pytest.approx(-0.15)  # (-0.3 + 0) / 2
    assert comparison.brier.interval == pytest.approx((-0.3, 0.0))  # resampling x and y
    assert (comparison.brier.better, comparison.brier.worse) == (1, 0)
    assert comparison.brier.p_value == 1.0
    assert comparison.log_loss.difference == pytest.approx(-0.3)
    assert comparison.distance == pytest.approx(0.15)  # half the L1 distances on x and y
    row = ForecastRow(
        "a",
        {
            "x": {"up": 0.8, "down": 0.2},
            "y": {"up": 0.6, "down": 0.4},
            "z": {"up": 0.4, "down": 0.6},
        },
    )
    assert confidence(a, row) == pytest.approx(2 / 3)  # (0.8 + 0.6 + 0.6) / 3 on x, y, z


def test_forecast_table_on_the_command_line(workspace):
    result = CliRunner().invoke(
        cli.app,
        [
            "--workspace",
            str(workspace.root),
            "forecast-table",
            "-d",
            "agriculture-2021",
            "-l",
            "qwen3.7-flash",
            "-p",
            "apple-avocado",
            "-j",
            "jev-1.14",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "# State forecasts: agriculture-2021 / apple-avocado" in result.output
    assert "| apple yield change | 25.0% ✗ | 28.0% ✗ | 33.3% ≈ | -5.3% (decrease) |" in (
        result.output
    )
    assert (
        "## Reproduce\n\n```bash\ncd DeLLMa\n.venv/bin/dellma forecast-table \\\n"
        "  --domain agriculture-2021 --llm qwen3.7-flash --problem apple-avocado"
        " --jev jev-1.14\n```"
    ) in result.output
    assert result.output.count("## Reproduce") == 1  # once, with every preset in one --jev
