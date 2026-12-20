import json

import pytest
from typer.testing import CliRunner

from dellma import cli
from dellma.storage import RunDirectory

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
    block = f"## Reproduce\n\n```bash\ncd DeLLMa\n.venv/bin/dellma report \\\n  {runs} --markdown"
    assert f"{block}\n```" in report.output  # the block repeats the command as run


def test_evaluate_scores_a_run_again(dellma, scratch):
    dellma("run", *AGRICULTURE, "-m", "dellma", "--limit", "1")
    run = scratch.runs_dir / "agriculture-2021" / "qwen3.7-flash" / "dellma"
    (run / "metrics.json").unlink()
    rescored = dellma("evaluate", str(run))
    assert rescored.exit_code == 0, rescored.output
    assert (run / "metrics.json").exists()


def test_unknown_preset_is_a_clear_error(dellma):
    result = dellma("run", *AGRICULTURE, "-m", "dellma-pairs")
    assert result.exit_code == 2
    assert "Available:" in result.output


def test_another_seed_is_another_run_with_other_samples(dellma, scratch):
    dellma("run", *AGRICULTURE, "-m", "dellma", "--limit", "1")
    seeded = dellma("run", *AGRICULTURE, "-m", "dellma", "--limit", "1", "--seed", "1")
    assert seeded.exit_code == 0, seeded.output
    runs = scratch.runs_dir / "agriculture-2021" / "qwen3.7-flash"
    plans = [
        json.loads((runs / name / "problems" / "apple-avocado.json").read_text())["plan"]
        for name in ("dellma", "dellma+seed=1")
    ]
    assert plans[0]["batches"] == plans[1]["batches"]  # the same actions and minibatches
    assert plans[0]["samples"] != plans[1]["samples"]  # drawn from other states
    assert RunDirectory(runs / "dellma+seed=1").load_config().seed == 1
    assert not (runs / "dellma+seed=0").exists()


def test_a_run_directory_refuses_another_seed(dellma, scratch):
    dellma("run", *AGRICULTURE, "-m", "dellma", "--limit", "1")
    again = dellma(
        "run", *AGRICULTURE, "-m", "dellma", "--limit", "1", "--seed", "2", "--name", "dellma"
    )
    assert again.exit_code == 2
    assert "different config (seed)" in again.output
