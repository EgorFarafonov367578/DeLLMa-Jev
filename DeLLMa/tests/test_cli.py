import pytest
from typer.testing import CliRunner

from dellma import cli

from .conftest import FakeLLM


class FakeLLMs:
    def __init__(self, *args, **kwargs):
        self.llm = FakeLLM()

    def __call__(self, transcript):
        return self.llm

    async def aclose(self):
        pass


@pytest.fixture
def dellma(scratch, monkeypatch):
    monkeypatch.setattr(cli, "OpenAILLMs", FakeLLMs)
    runner = CliRunner()

    def invoke(*arguments: str):
        return runner.invoke(cli.app, ["--workspace", str(scratch.root), *arguments])

    return invoke


AGRICULTURE = ("-d", "agriculture-2021", "-l", "qwen3.7-flash")


def test_dry_run_counts_the_calls_without_asking(dellma, scratch):
    result = dellma("run", *AGRICULTURE, "-m", "dellma", "--sizes", "2", "--dry-run")
    assert result.exit_code == 0, result.output
    assert "21 problems to elicit" in result.output
    assert not scratch.runs_dir.exists()


def test_run_then_report(dellma, scratch):
    result = dellma("run", *AGRICULTURE, "-m", "zero-shot", "-m", "cot", "--limit", "2")
    assert result.exit_code == 0, result.output
    runs = scratch.runs_dir / "agriculture-2021" / "qwen3.7-flash"
    assert (runs / "zero-shot" / "metrics.json").exists()

    report = dellma("report", str(runs), "--markdown")
    assert report.exit_code == 0, report.output
    assert "| qwen3.7-flash · cot | 0.0 | 0.0 | 65.7 | 0 | 2/120 |" in report.output
    assert "| random choice | 50.0 |" in report.output


def test_offline_evaluation_cannot_change_the_elicitation(dellma, scratch):
    dellma("run", *AGRICULTURE, "-m", "dellma", "--limit", "1")
    run = scratch.runs_dir / "agriculture-2021" / "qwen3.7-flash" / "dellma"
    rescored = dellma("evaluate", str(run), "--set", "method.aggregations.pairs.alpha=0.1")
    assert rescored.exit_code == 0, rescored.output
    refused = dellma("evaluate", str(run), "--set", "method.sampling.overlap=0.5")
    assert refused.exit_code == 2
    assert "Only method.aggregations" in refused.output


def test_unknown_preset_is_a_clear_error(dellma):
    result = dellma("run", *AGRICULTURE, "-m", "dellma-pairs")
    assert result.exit_code == 2
    assert "Available:" in result.output
