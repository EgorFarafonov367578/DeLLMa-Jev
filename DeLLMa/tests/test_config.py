import pytest
from pydantic import ValidationError

from dellma.config import config_differences
from dellma.domain import Domain
from dellma.sampling import PerActionSampling
from dellma.storage import RunConfigMismatchError, RunDirectory
from dellma.workspace import PresetNotFoundError

from .conftest import compose


def test_presets_compose_into_an_experiment(workspace):
    config = compose(workspace, method="dellma")
    assert config.domain.name == "agriculture-2021"
    assert config.llm.model == "qwen/qwen3.7-flash"
    assert config.method.sampling == PerActionSampling()
    assert set(config.method.aggregations) == {"pairs", "top1"}


def test_unknown_preset_lists_the_available_ones(workspace):
    with pytest.raises(PresetNotFoundError, match="zero-shot"):
        compose(workspace, method="zero-shoot")


def test_unknown_keys_are_rejected(workspace, tmp_path):
    preset = tmp_path / "typo.yaml"
    preset.write_text("kind: direct\nsample: 3\n")
    with pytest.raises(ValidationError):
        compose(workspace, method=str(preset))


def test_config_differences(workspace):
    old = compose(workspace, method="dellma")
    new = old.model_copy(update={"seed": 1})
    assert config_differences(old, new) == ["seed"]


def test_a_run_directory_refuses_a_different_config(workspace, tmp_path):
    run = RunDirectory(tmp_path / "run")
    config = compose(workspace, method="dellma")
    run.bind(config)
    run.bind(config)
    with pytest.raises(RunConfigMismatchError, match="seed"):
        run.bind(config.model_copy(update={"seed": 1}))


@pytest.mark.parametrize(
    ("domain", "first_ids"),
    [
        ("agriculture-2021", ["apple-avocado", "apple-grape"]),
        ("stocks-2023-12", ["amd-dis", "amd-gme"]),
    ],
)
def test_domains_enumerate_all_subsets(workspace, domain, first_ids):
    problems = Domain(compose(workspace, domain=domain).domain).problems()
    assert len(problems) == 120
    assert [problem.id for problem in problems[:2]] == first_ids
    assert problems[0].actions[1].label.startswith("Action 2. ")
