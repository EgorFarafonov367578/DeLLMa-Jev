"""Where configs, data, forecasting artifacts and runs live inside a project directory."""

from dataclasses import dataclass
from pathlib import Path


class PresetNotFoundError(LookupError):
    pass


@dataclass(frozen=True)
class Workspace:
    root: Path

    @property
    def runs_dir(self) -> Path:
        return self.root / "runs"

    @property
    def env_file(self) -> Path:
        return self.root / ".env"

    def resolve(self, path: Path) -> Path:
        return path if path.is_absolute() else self.root / path

    def artifacts_dir(self, domain: str, llm: str) -> Path:
        return self.root / "artifacts" / domain / llm

    def preset(self, kind: str, name: str) -> Path:
        """`name` is a preset under configs/<kind>/ or a path to a YAML file."""
        if name.endswith((".yaml", ".yml")):
            return self.resolve(Path(name))
        path = self.root / "configs" / kind / f"{name}.yaml"
        if not path.exists():
            available = ", ".join(sorted(self.presets(kind))) or "none"
            raise PresetNotFoundError(f"No {kind} preset {name!r}. Available: {available}")
        return path

    def presets(self, kind: str) -> list[str]:
        return [path.stem for path in (self.root / "configs" / kind).glob("*.yaml")]
