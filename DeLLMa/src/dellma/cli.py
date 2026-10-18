"""Command line interface: `dellma run | evaluate | report | forecast | import-legacy`."""

import asyncio
import logging
from collections.abc import Iterator
from contextlib import aclosing, contextmanager, suppress
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn

from dellma.config import ConfigError, ExperimentSpec, load_domain, load_llm
from dellma.domain import DomainConfig
from dellma.evaluation import OfflineOverrideError, RunEvaluation, evaluate_run
from dellma.forecasting import Forecaster, MissingArtifactError
from dellma.legacy import Presets, find_legacy_runs, import_legacy_run
from dellma.llm import LLMConfig, MissingApiKeyError, OpenAILLMs, TranscriptMismatchError
from dellma.problem import ProblemSelection
from dellma.report import results_markdown, results_table
from dellma.runner import ExperimentRunner, RunResult
from dellma.storage import RunConfigMismatchError, RunDirectory
from dellma.workspace import PresetNotFoundError, Workspace

app = typer.Typer(
    help="DeLLMa: decision making under uncertainty with LLMs (ICLR 2025).",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()

USER_ERRORS = (
    ConfigError,
    MissingApiKeyError,
    MissingArtifactError,
    OfflineOverrideError,
    PresetNotFoundError,
    RunConfigMismatchError,
    TranscriptMismatchError,
    ValidationError,
)

Domain = Annotated[str, typer.Option("--domain", "-d", help="Preset in configs/domains or a YAML.")]
Llm = Annotated[str, typer.Option("--llm", "-l", help="Preset in configs/llms or a YAML.")]
Overrides = Annotated[
    list[str] | None, typer.Option("--set", help="Override a config value: key.path=value.")
]
Markdown = Annotated[bool, typer.Option("--markdown", help="Print a Markdown table.")]
RunPaths = Annotated[
    list[Path], typer.Argument(help="Run directories, or folders containing them.")
]


@app.callback()
def main(
    context: typer.Context,
    workspace: Annotated[Path, typer.Option(help="Project directory with configs/ and data/.")] = (
        Path(".")
    ),
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(message)s",
        handlers=[RichHandler(console=console, show_path=False)],
    )
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    context.obj = Workspace(workspace.resolve())


@app.command()
def run(
    context: typer.Context,
    domain: Domain,
    llm: Llm,
    methods: Annotated[
        list[str], typer.Option("--method", "-m", help="Preset in configs/methods; repeatable.")
    ],
    overrides: Overrides = None,
    name: Annotated[str | None, typer.Option(help="Run name (default: method+overrides).")] = None,
    sizes: Annotated[
        str | None, typer.Option(help="Only problems with these numbers of actions, e.g. 2,3.")
    ] = None,
    limit: Annotated[int | None, typer.Option(help="Only the first N problems.")] = None,
    workers: Annotated[int, typer.Option(help="Parallel LLM requests.")] = 8,
    artifacts_from: Annotated[
        str | None, typer.Option(help="Use the report summary and state forecast of this LLM.")
    ] = None,
    dry_run: Annotated[bool, typer.Option(help="Show what would be asked; ask nothing.")] = False,
) -> None:
    """Run methods on a domain (resumes unfinished runs), then evaluate them."""
    if name and len(methods) > 1:
        raise typer.BadParameter("--name needs a single --method")
    workspace: Workspace = context.obj
    selection = ProblemSelection(_parse_sizes(sizes), limit)
    with _reporting_user_errors():
        specs = [
            ExperimentSpec(domain, llm, m, tuple(overrides or ()), artifacts_from) for m in methods
        ]
        runners = [_runner(workspace, spec, name, selection) for spec in specs]
        if dry_run:
            for runner in runners:
                _print_preview(workspace, runner)
            return
        unfinished = sum(_execute(workspace, runner, workers) for runner in runners)
        evaluations = [_evaluate_and_save(workspace, runner.run_directory) for runner in runners]
    console.print(results_table(evaluations))
    if unfinished:
        console.print(f"[yellow]{unfinished} problems are unfinished; run again to retry them.")
        raise typer.Exit(1)


@app.command()
def evaluate(
    context: typer.Context,
    runs: RunPaths,
    overrides: Overrides = None,
    markdown: Markdown = False,
) -> None:
    """Score runs again, e.g. with other aggregation settings (no LLM calls)."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        if overrides:
            evaluations = [evaluate_run(workspace, run, overrides) for run in _find_runs(runs)]
        else:
            evaluations = [_evaluate_and_save(workspace, run) for run in _find_runs(runs)]
    _print_results(evaluations, markdown)


@app.command()
def report(context: typer.Context, runs: RunPaths, markdown: Markdown = False) -> None:
    """Results table of runs, from their saved metrics when those are up to date."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        evaluations = [_latest_evaluation(workspace, run) for run in _find_runs(runs)]
    _print_results(evaluations, markdown)


@app.command()
def forecast(context: typer.Context, domain: Domain, llm: Llm) -> None:
    """Steps 1-2 of DeLLMa: summarize the report and forecast the state, if not done yet."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        domain_config, llm_config = load_domain(workspace, domain), load_llm(workspace, llm)
        asyncio.run(_forecast(workspace, domain_config, llm_config))
    console.print(
        f"Artifacts are in {workspace.artifacts_dir(domain_config.name, llm_config.name)}"
    )


@app.command("import-legacy")
def import_legacy(
    context: typer.Context,
    source: Annotated[Path, typer.Argument(help="A results folder of the original code.")],
    domain: Domain,
    llm: Llm,
    dellma_preset: Annotated[str, typer.Option(help="Preset for rank-minibatch runs.")] = "dellma",
    naive_preset: Annotated[str, typer.Option(help="Preset for rank runs.")] = "dellma-naive",
) -> None:
    """Import runs of the original DeLLMa code as run directories and evaluate them."""
    workspace: Workspace = context.obj
    presets = Presets(dellma_preset, naive_preset)
    with _reporting_user_errors():
        legacy_runs = list(find_legacy_runs(source, domain, llm, presets))
        evaluations = [
            _evaluate_and_save(workspace, import_legacy_run(workspace, legacy))
            for legacy in legacy_runs
        ]
    _print_results(evaluations, markdown=False)


def _runner(
    workspace: Workspace, spec: ExperimentSpec, name: str | None, selection: ProblemSelection
) -> ExperimentRunner:
    config = spec.compose(workspace)
    run_directory = RunDirectory.of(workspace, config, name or spec.run_name)
    return ExperimentRunner(workspace, config, run_directory, selection)


def _execute(workspace: Workspace, runner: ExperimentRunner, workers: int) -> int:
    """Runs one experiment with a progress bar; returns the number of unfinished problems."""
    llms = OpenAILLMs(runner.config.llm, workspace.env_file, max_concurrency=workers)
    label = _relative(workspace, runner.run_directory.path)
    return len(asyncio.run(_run_with_progress(runner, llms, label)).failed)


async def _run_with_progress(runner: ExperimentRunner, llms: OpenAILLMs, label: str) -> RunResult:
    columns = (
        TextColumn("{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
    )
    with Progress(*columns, console=console) as progress:
        task = progress.add_task(label, total=len(runner.preview().pending))
        async with aclosing(llms):
            return await runner.run(llms, on_problem_done=lambda: progress.advance(task))


async def _forecast(workspace: Workspace, domain: DomainConfig, llm: LLMConfig) -> None:
    async with aclosing(OpenAILLMs(llm, workspace.env_file)) as llms:
        await Forecaster(workspace, domain, llm.name, llms).forecast(with_beliefs=True)


def _evaluate_and_save(workspace: Workspace, run: RunDirectory) -> RunEvaluation:
    evaluation = evaluate_run(workspace, run)
    run.metrics_path.write_text(evaluation.model_dump_json(indent=1))
    return evaluation


def _latest_evaluation(workspace: Workspace, run: RunDirectory) -> RunEvaluation:
    """Saved metrics, unless the run changed since or they were saved by an older version."""
    if run.metrics_path.exists() and not run.changed_since(run.metrics_path.stat().st_mtime):
        with suppress(ValidationError):
            return RunEvaluation.model_validate_json(run.metrics_path.read_text())
    return _evaluate_and_save(workspace, run)


def _find_runs(paths: list[Path]) -> list[RunDirectory]:
    runs = []
    for path in paths:
        if RunDirectory(path).exists():
            runs.append(RunDirectory(path))
        else:
            runs += [RunDirectory(config.parent) for config in sorted(path.glob("**/config.yaml"))]
    if not runs:
        raise typer.BadParameter(f"No run directories in {', '.join(map(str, paths))}")
    return runs


def _print_preview(workspace: Workspace, runner: ExperimentRunner) -> None:
    preview = runner.preview()
    console.print(
        f"[bold]{_relative(workspace, runner.run_directory.path)}[/]: "
        f"{len(preview.pending)} problems to elicit ({preview.finished} done), "
        f"up to {preview.llm_calls} LLM calls"
    )
    for path in preview.missing_artifacts:
        console.print(f"  will first generate {_relative(workspace, path)}")


def _relative(workspace: Workspace, path: Path) -> str:
    return (
        str(path.relative_to(workspace.root)) if path.is_relative_to(workspace.root) else str(path)
    )


def _print_results(evaluations: list[RunEvaluation], markdown: bool) -> None:
    if markdown:
        console.print(results_markdown(evaluations), markup=False, soft_wrap=True)
    else:
        console.print(results_table(evaluations))


def _parse_sizes(sizes: str | None) -> frozenset[int] | None:
    return frozenset(int(size) for size in sizes.split(",")) if sizes else None


@contextmanager
def _reporting_user_errors() -> Iterator[None]:
    try:
        yield
    except USER_ERRORS as error:
        console.print(f"[red]error:[/] {error}")
        raise typer.Exit(2) from error
