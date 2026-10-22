"""Imports result folders of the original DeLLMa code (results*/) as run directories.

The old layout keeps prompts as text and answers as loose JSON, so all parsing of that format is
confined to this module: sampled state-action pairs are read back from the prompt lines, and
answers are read the way the original evaluator read them.
"""

import json
import logging
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from dellma.answers import DecisionAnswer, RankingAnswer
from dellma.config import ExperimentConfig, ExperimentSpec
from dellma.domain import Domain
from dellma.methods.chain_of_thought import ChainOfThoughtRecord
from dellma.methods.dellma import DeLLMaRecord
from dellma.methods.direct import DirectRecord
from dellma.problem import DecisionProblem
from dellma.sampling import (
    PerActionSampling,
    SamplingPlan,
    StateActionSample,
    UniformActionSampling,
    minibatch_stride,
)
from dellma.storage import RunDirectory
from dellma.workspace import Workspace

logger = logging.getLogger(__name__)

DOMAIN_FOLDERS = {"agriculture-2021": "agriculture/2021", "stocks-2023-12": "stocks"}
DIRECT_METHODS = ("zero-shot", "self-consistency", "cot")
DELLMA_FOLDERS = ("dellma", "dmuu")
MINIBATCH_PARAMETERS = re.compile(
    r"sample_size=(?P<samples>\d+)_minibatch_size=(?P<size>\d+)_overlap_pct=(?P<overlap>\d+)"
)
PAIR_LINE = re.compile(
    r"^- State-Action Pair (?P<position>\d+)\. State: (?P<state>.*); "
    r"Action (?P<action>\d+)\."
)


@dataclass(frozen=True)
class LegacyRun:
    folder: Path
    spec: ExperimentSpec
    sampling: PerActionSampling | None = None
    """The sampling of an ablation run, when it differs from the preset's."""


@dataclass(frozen=True)
class Presets:
    dellma: str = "dellma"
    naive: str = "dellma-naive"


def find_legacy_runs(
    root: Path, domain: str, llm: str, presets: Presets = Presets()
) -> Iterator[LegacyRun]:
    base = root / DOMAIN_FOLDERS[domain]
    for method in DIRECT_METHODS:
        if (base / method).is_dir():
            yield LegacyRun(base / method, ExperimentSpec(domain, llm, method))
    for folder in [base / name for name in DELLMA_FOLDERS if (base / name).is_dir()]:
        if (folder / "rank").is_dir():
            yield LegacyRun(folder / "rank", ExperimentSpec(domain, llm, presets.naive))
        for minibatch in sorted((folder / "rank-minibatch").glob("*")):
            spec = ExperimentSpec(domain, llm, presets.dellma)
            yield LegacyRun(minibatch, spec, _minibatch_sampling(minibatch.name))


def import_legacy_run(workspace: Workspace, legacy: LegacyRun) -> RunDirectory:
    config = legacy.spec.compose(workspace)
    name = legacy.spec.method
    if legacy.sampling is not None:
        name += _ablation_suffix(config.method.sampling, legacy.sampling)
        config = _with_sampling(config, legacy.sampling)
    run = RunDirectory.of(workspace, config, name)
    run.bind(config)
    for problem in Domain(config.domain).problems():
        if folder := _problem_folder(legacy.folder, problem):
            run.save_record(problem.id, _read_record(folder, problem, config))
    return run


def _problem_folder(method_folder: Path, problem: DecisionProblem) -> Path | None:
    """Folders are named by the lower-cased product ids, except those of some stock runs."""
    names = [problem.id, "-".join(product.id for product in problem.products)]
    return next(
        (method_folder / name for name in names if (method_folder / name / "response").is_dir()),
        None,
    )


def _minibatch_sampling(folder_name: str) -> PerActionSampling:
    parameters = MINIBATCH_PARAMETERS.fullmatch(folder_name)
    if parameters is None:
        raise ValueError(f"Unrecognized DeLLMa result folder {folder_name!r}")
    return PerActionSampling(
        samples_per_action=int(parameters["samples"]),
        minibatch_size=int(parameters["size"]),
        overlap=int(parameters["overlap"]) / 100,
    )


def _ablation_suffix(preset: BaseModel, sampling: PerActionSampling) -> str:
    """`+sampling.samples_per_action=16` for each value that differs from the preset, so runs with
    the preset's sampling keep the plain preset name."""
    preset_values = preset.model_dump()
    return "".join(
        f"+sampling.{field}={value}"
        for field, value in sampling.model_dump().items()
        if preset_values.get(field) != value
    )


def _with_sampling(config: ExperimentConfig, sampling: PerActionSampling) -> ExperimentConfig:
    method = config.method.model_copy(update={"sampling": sampling})
    return config.model_copy(update={"method": method})


def _read_record(folder: Path, problem: DecisionProblem, config: ExperimentConfig) -> BaseModel:
    match config.method.kind:
        case "direct":
            return _read_direct(folder, problem)
        case "cot":
            return _read_chain_of_thought(folder, problem)
        case "dellma":
            return _read_dellma(folder, problem, config)
    raise ValueError(f"Unknown method kind {config.method.kind!r}")


def _read_direct(folder: Path, problem: DecisionProblem) -> DirectRecord:
    """Self-consistency stored the individual answers under 'explanation'."""
    answer = _read_json(folder / "response" / "response_0.json")
    votes = answer.get("explanation")
    return DirectRecord(
        votes=[
            _decision(problem, vote) for vote in (votes if isinstance(votes, list) else [answer])
        ]
    )


def _read_chain_of_thought(folder: Path, problem: DecisionProblem) -> ChainOfThoughtRecord:
    chain_file = next(
        path
        for path in [folder / "prompt" / "prompt.json", folder / "prompt" / "prompt_0.json"]
        if path.exists()
    )
    chain = _read_json(chain_file)
    return ChainOfThoughtRecord(
        factors=_as_object(chain[0]["response"]),
        likelihoods=_as_object(chain[1]["response"]),
        answer=_decision(problem, _read_json(folder / "response" / "response_0.json")),
    )


def _read_dellma(folder: Path, problem: DecisionProblem, config: ExperimentConfig) -> DeLLMaRecord:
    stride = _stride(config.method.sampling)
    samples: dict[int, StateActionSample] = {}
    batches, rankings, conflicts = [], [], 0
    for index in range(len(list((folder / "response").glob("response_*.json")))):
        batch = []
        for position, sample in _read_pairs(folder / "prompt" / f"prompt_{index}.txt", problem):
            sample_id = index * stride + position - 1
            conflicts += samples.setdefault(sample_id, sample) != sample
            batch.append(sample_id)
        batches.append(batch)
        rankings.append(_ranking(folder / "response" / f"response_{index}.json"))
    if conflicts:
        logger.warning(
            "%s: %d overlapping pairs differ between minibatches; keeping the first occurrence "
            "like the original evaluator",
            folder,
            conflicts,
        )
    plan = SamplingPlan(samples=[samples[i] for i in range(len(samples))], batches=batches)
    return DeLLMaRecord(plan=plan, rankings=rankings)


def _stride(sampling: PerActionSampling | UniformActionSampling) -> int:
    """Offset between the first pairs of consecutive minibatches (Naive has one minibatch)."""
    if isinstance(sampling, PerActionSampling):
        return minibatch_stride(sampling.minibatch_size, sampling.overlap)
    return 0


def _read_pairs(prompt: Path, problem: DecisionProblem) -> Iterator[tuple[int, StateActionSample]]:
    for line in prompt.read_text().splitlines():
        if match := PAIR_LINE.match(line):
            state = _parse_state(match["state"], list(problem.state_variables))
            action = int(match["action"]) - 1
            yield int(match["position"]), StateActionSample(state=state, action=action)


def _parse_state(text: str, variables: list[str]) -> dict[str, str]:
    """'climate condition: drought, apple yield change: up' -> {variable: value}; values may
    contain commas, so the text is only split before a known variable name."""
    names = "|".join(re.escape(variable) for variable in variables)
    assignments = re.split(rf", (?=(?:{names}): )", text)
    return dict(assignment.split(": ", 1) for assignment in assignments)


def _ranking(path: Path) -> RankingAnswer:
    """Unreadable answers count as empty rankings, as in the original evaluator."""
    answer = _read_json(path)
    rank = []
    if isinstance(answer, dict):
        rank = answer.get("rank") or answer.get("order") or []
    else:
        answer = {}
    return RankingAnswer(
        decision=str(answer.get("decision", "")),
        rank=[int(position) for position in rank],
        explanation=str(answer.get("explanation", "")),
    )


def _decision(problem: DecisionProblem, answer: dict[str, Any]) -> DecisionAnswer:
    """'action 2. avocado: 10 acres' -> the label of action 2, parsed as the original code did."""
    index = int(answer["decision"].split(".")[0].split()[1]) - 1
    return DecisionAnswer(
        decision=problem.actions[index].label, explanation=str(answer.get("explanation", ""))
    )


def _as_object(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {"answer": value}


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
