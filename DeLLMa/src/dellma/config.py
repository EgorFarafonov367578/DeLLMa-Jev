"""Experiment = domain + LLM + method (+ Jev, + seed), composed from YAML presets in configs/."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

from dellma.domain import DomainConfig
from dellma.jev import JevConfig
from dellma.llm import LLMConfig
from dellma.methods import MethodConfig, uses_jev
from dellma.workspace import Workspace


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    domain: DomainConfig
    llm: LLMConfig
    method: MethodConfig
    jev: JevConfig | None = None
    """Only for methods that ask Jev."""
    seed: int = Field(0, ge=0)
    """Seed of the state sampling; the LLM's answers are not seeded."""

    artifacts_from: str | None = None
    """Use the report summary and state forecast produced by another LLM (by its preset name)."""

    @property
    def artifacts_llm(self) -> str:
        return self.artifacts_from or self.llm.name

    @model_validator(mode="after")
    def _jev_matches_the_method(self) -> Self:
        if uses_jev(self.method) != (self.jev is not None):
            raise ValueError("a Jev config is needed by, and only by, methods that ask Jev")
        return self


class MissingJevError(ValueError):
    pass


@dataclass(frozen=True)
class ExperimentSpec:
    """An experiment as requested on the command line: preset names."""

    domain: str
    llm: str
    method: str
    artifacts_from: str | None = None
    jev: str | None = None
    """Used only if the method asks Jev, so one Jev can be given for several methods."""
    seed: int = 0

    def compose(self, workspace: Workspace) -> ExperimentConfig:
        raw: dict[str, Any] = {
            "domain": read_preset(workspace, "domains", self.domain),
            "llm": read_preset(workspace, "llms", self.llm),
            "method": read_preset(workspace, "methods", self.method),
            "seed": self.seed,
        }
        if uses_jev(_METHOD.validate_python(raw["method"])):
            if self.jev is None:
                available = ", ".join(sorted(workspace.presets("jevs"))) or "none"
                raise MissingJevError(
                    f"{self.method} asks Jev; choose a Jev with --jev ({available})"
                )
            raw["jev"] = read_preset(workspace, "jevs", self.jev)
        if self.artifacts_from:
            raw["artifacts_from"] = self.artifacts_from
        return ExperimentConfig.model_validate(raw)


_METHOD: TypeAdapter[MethodConfig] = TypeAdapter(MethodConfig)


def load_domain(workspace: Workspace, name: str) -> DomainConfig:
    return DomainConfig.model_validate(read_preset(workspace, "domains", name))


def load_llm(workspace: Workspace, name: str) -> LLMConfig:
    return LLMConfig.model_validate(read_preset(workspace, "llms", name))


def load_jev(workspace: Workspace, name: str) -> JevConfig:
    return JevConfig.model_validate(read_preset(workspace, "jevs", name))


def read_preset(workspace: Workspace, kind: str, name: str) -> Any:
    return read_yaml(workspace.preset(kind, name))


def read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text())


def write_yaml(path: Path, data: Any) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100))


def config_differences(old: ExperimentConfig, new: ExperimentConfig) -> list[str]:
    """Dotted keys whose values differ, e.g. ['method.sampling.overlap']."""
    old_values = _flatten(old.model_dump(mode="json"))
    new_values = _flatten(new.model_dump(mode="json"))
    keys = old_values.keys() | new_values.keys()
    return sorted(key for key in keys if old_values.get(key) != new_values.get(key))


def _flatten(tree: Any, prefix: str = "") -> dict[str, Any]:
    if not isinstance(tree, dict):
        return {prefix: tree}
    flat: dict[str, Any] = {}
    for key, value in tree.items():
        flat |= _flatten(value, f"{prefix}.{key}" if prefix else key)
    return flat
