"""A run directory holds everything about one experiment, so evaluation needs no extra flags.

config.yaml         the resolved experiment config
problems/<id>.json  one record per fully elicited decision problem
transcript.jsonl    every LLM and Jev call: request, answer, usage (also the resume cache)
metrics.json        the latest evaluation
"""

from functools import cached_property
from pathlib import Path

from pydantic import BaseModel

from dellma.config import ExperimentConfig, config_differences, read_yaml, write_yaml
from dellma.transcript import Transcript
from dellma.workspace import Workspace


class RunConfigMismatchError(ValueError):
    pass


class RunDirectory:
    def __init__(self, path: Path):
        self.path = path

    @classmethod
    def of(cls, workspace: Workspace, config: ExperimentConfig, name: str) -> "RunDirectory":
        """The default location: runs/<domain>/<llm>/<name>, or runs/<domain>/<llm>/<jev>/<name>
        for methods that ask Jev."""
        directory = workspace.runs_dir / config.domain.name / config.llm.name
        if config.jev is not None:
            directory /= config.jev.name
        return cls(directory / name)

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def _config_path(self) -> Path:
        return self.path / "config.yaml"

    @property
    def _records_dir(self) -> Path:
        return self.path / "problems"

    @property
    def metrics_path(self) -> Path:
        return self.path / "metrics.json"

    @property
    def transcript_path(self) -> Path:
        return self.path / "transcript.jsonl"

    def exists(self) -> bool:
        return self._config_path.exists()

    def load_config(self) -> ExperimentConfig:
        return ExperimentConfig.model_validate(read_yaml(self._config_path))

    def bind(self, config: ExperimentConfig) -> None:
        """Start a new run with `config`, or check that an existing run used the same one."""
        if not self.exists():
            self.path.mkdir(parents=True, exist_ok=True)
            write_yaml(self._config_path, config.model_dump(mode="json"))
            return
        if differences := config_differences(self.load_config(), config):
            raise RunConfigMismatchError(
                f"{self.path} was run with a different config ({', '.join(differences)}). "
                "Choose another run name or remove the directory."
            )

    def changed_since(self, timestamp: float) -> bool:
        files = [self._config_path, self.transcript_path, *self._records_dir.glob("*.json")]
        return any(path.exists() and path.stat().st_mtime > timestamp for path in files)

    @cached_property
    def transcript(self) -> Transcript:
        """One instance, shared by the LLM and Jev of a run."""
        return Transcript(self.transcript_path)

    def has_record(self, problem_id: str) -> bool:
        return self._record_path(problem_id).exists()

    def save_record(self, problem_id: str, record: BaseModel) -> None:
        self._records_dir.mkdir(parents=True, exist_ok=True)
        self._record_path(problem_id).write_text(record.model_dump_json(indent=1))

    def load_records[R: BaseModel](self, record_type: type[R]) -> dict[str, R]:
        return {
            path.stem: record_type.model_validate_json(path.read_text())
            for path in sorted(self._records_dir.glob("*.json"))
        }

    def _record_path(self, problem_id: str) -> Path:
        return self._records_dir / f"{problem_id}.json"
