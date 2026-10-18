"""Experiment = domain + LLM + method (+ seed), composed from YAML presets in configs/."""

import copy
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict

from dellma.domain import DomainConfig
from dellma.llm import LLMConfig
from dellma.methods import MethodConfig
from dellma.workspace import Workspace


class ConfigError(ValueError):
    pass


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    domain: DomainConfig
    llm: LLMConfig
    method: MethodConfig
    seed: int = 0
    artifacts_from: str | None = None
    """Use the report summary and state forecast produced by another LLM (by its preset name)."""

    @property
    def artifacts_llm(self) -> str:
        return self.artifacts_from or self.llm.name


@dataclass(frozen=True)
class ExperimentSpec:
    """An experiment as requested on the command line: preset names plus `key=value` overrides."""

    domain: str
    llm: str
    method: str
    overrides: tuple[str, ...] = ()
    artifacts_from: str | None = None

    @property
    def run_name(self) -> str:
        """`dellma`, or `dellma+sampling.samples_per_action=16` when overridden."""
        suffix = "".join(f"+{override.removeprefix('method.')}" for override in self.overrides)
        return self.method + suffix

    def compose(self, workspace: Workspace) -> ExperimentConfig:
        raw: dict[str, Any] = {
            "domain": read_preset(workspace, "domains", self.domain),
            "llm": read_preset(workspace, "llms", self.llm),
            "method": read_preset(workspace, "methods", self.method),
        }
        if self.artifacts_from:
            raw["artifacts_from"] = self.artifacts_from
        return ExperimentConfig.model_validate(apply_overrides(raw, self.overrides))


def load_domain(workspace: Workspace, name: str) -> DomainConfig:
    return DomainConfig.model_validate(read_preset(workspace, "domains", name))


def load_llm(workspace: Workspace, name: str) -> LLMConfig:
    return LLMConfig.model_validate(read_preset(workspace, "llms", name))


def read_preset(workspace: Workspace, kind: str, name: str) -> Any:
    return read_yaml(workspace.preset(kind, name))


def read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text())


def write_yaml(path: Path, data: Any) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100))


def apply_overrides(raw: dict[str, Any], overrides: Iterable[str]) -> dict[str, Any]:
    """`method.sampling.overlap=0.5` sets raw['method']['sampling']['overlap'] to 0.5."""
    result = copy.deepcopy(raw)
    for override in overrides:
        key, separator, value = override.partition("=")
        if not separator or not key:
            raise ConfigError(f"Overrides look like key.path=value, got {override!r}")
        _assign(result, key.split("."), yaml.safe_load(value))
    return result


def config_differences(old: ExperimentConfig, new: ExperimentConfig) -> list[str]:
    """Dotted keys whose values differ, e.g. ['method.sampling.overlap']."""
    old_values = _flatten(old.model_dump(mode="json"))
    new_values = _flatten(new.model_dump(mode="json"))
    keys = old_values.keys() | new_values.keys()
    return sorted(key for key in keys if old_values.get(key) != new_values.get(key))


def _assign(tree: dict[str, Any], path: Sequence[str], value: Any) -> None:
    *parents, leaf = path
    for name in parents:
        tree = tree.setdefault(name, {})
        if not isinstance(tree, dict):
            raise ConfigError(f"Cannot override inside {name!r}: it is not a mapping")
    tree[leaf] = value


def _flatten(tree: Any, prefix: str = "") -> dict[str, Any]:
    if not isinstance(tree, dict):
        return {prefix: tree}
    flat: dict[str, Any] = {}
    for key, value in tree.items():
        flat |= _flatten(value, f"{prefix}.{key}" if prefix else key)
    return flat
