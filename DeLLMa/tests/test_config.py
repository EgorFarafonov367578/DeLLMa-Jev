import pytest
from pydantic import ValidationError

from dellma.config import ConfigError, ExperimentSpec, config_differences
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


def test_overrides_are_typed_and_named(workspace):
    spec = ExperimentSpec(
        "agriculture-2021",
        "qwen3.7-flash",
        "dellma",
        ("method.sampling.overlap=0.5", "method.aggregations.pairs.alpha=1e-3"),
    )
    config = spec.compose(workspace)
    assert config.method.sampling.overlap == 0.5
    assert config.method.aggregations["pairs"].alpha == 0.001
    assert spec.run_name == "dellma+sampling.overlap=0.5+aggregations.pairs.alpha=1e-3"


def test_unknown_preset_lists_the_available_ones(workspace):
    with pytest.raises(PresetNotFoundError, match="zero-shot"):
        compose(workspace, method="zero-shoot")


def test_malformed_override(workspace):
    with pytest.raises(ConfigError):
        compose(workspace, overrides=("method.samples",))


def test_unknown_keys_are_rejected(workspace):
    with pytest.raises(ValidationError):
        compose(workspace, overrides=("method.sample=3",))


def test_config_differences(workspace):
    old = compose(workspace, method="dellma")
    new = compose(workspace, method="dellma", overrides=("method.sampling.overlap=0.5",))
    assert config_differences(old, new) == ["method.sampling.overlap"]


def test_a_run_directory_refuses_a_different_config(workspace, tmp_path):
    run = RunDirectory(tmp_path / "run")
    run.bind(compose(workspace, method="dellma"))
    run.bind(compose(workspace, method="dellma"))
    with pytest.raises(RunConfigMismatchError, match=r"method\.sampling\.overlap"):
        run.bind(compose(workspace, method="dellma", overrides=("method.sampling.overlap=0.5",)))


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
