"""Command line interface:
`dellma run | evaluate | report | compare | rankings | forecast | forecast-table | rules |
import-legacy`.
"""

import asyncio
import logging
from collections.abc import Iterator
from contextlib import aclosing, contextmanager, suppress
from functools import partial
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn

from dellma.compare import (
    ComparisonError,
    comparison_tables,
    product_ids_by_problem,
    seed_tables,
    split_tables,
    stability_tables,
)
from dellma.config import (
    ExperimentSpec,
    MissingJevError,
    load_domain,
    load_jev,
    load_llm,
)
from dellma.domain import DomainConfig
from dellma.evaluation import RunEvaluation, evaluate_run
from dellma.forecast_table import (
    forecast_table as load_forecast_table,
)
from dellma.forecast_table import (
    markdown_forecast_table,
    plot_forecast_table,
)
from dellma.forecasting import Forecaster, MissingArtifactError
from dellma.jev import Jev, JevConfig
from dellma.legacy import Presets, find_legacy_runs, import_legacy_run
from dellma.llm import LLMConfig, MissingApiKeyError, OpenAILLMs, TranscriptMismatchError
from dellma.methods.fixed_utility import FixedUtilityError
from dellma.problem import ProblemSelection
from dellma.rankings import (
    RankingsError,
    agreement_table,
    comparison_table,
    load_tables,
    reweighing_tables,
    seed_table,
    situation_table,
    table_variants,
    thinning_tables,
    weighing_tables,
)
from dellma.realized import RealizedStateError
from dellma.report import (
    TableData,
    analysis_markdown,
    analysis_table,
    analysis_tables,
    results_markdown,
    results_table,
)
from dellma.rules import accuracy_table, rules_of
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
    ComparisonError,
    FixedUtilityError,
    MissingApiKeyError,
    MissingArtifactError,
    MissingJevError,
    PresetNotFoundError,
    RankingsError,
    RealizedStateError,
    RunConfigMismatchError,
    TranscriptMismatchError,
    ValidationError,
)

Domain = Annotated[str, typer.Option("--domain", "-d", help="Preset in configs/domains or a YAML.")]
Llm = Annotated[str, typer.Option("--llm", "-l", help="Preset in configs/llms or a YAML.")]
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
    for chatty in ("httpx2", "typesafe_sdk"):
        logging.getLogger(chatty).setLevel(logging.WARNING)
    context.obj = Workspace(workspace.resolve())


@app.command()
def run(
    context: typer.Context,
    domain: Domain,
    llm: Llm,
    methods: Annotated[
        list[str], typer.Option("--method", "-m", help="Preset in configs/methods; repeatable.")
    ],
    jev: Annotated[
        str | None,
        typer.Option("--jev", "-j", help="Preset in configs/jevs, for the methods that ask Jev."),
    ] = None,
    name: Annotated[str | None, typer.Option(help="Run name (default: the method).")] = None,
    sizes: Annotated[
        str | None, typer.Option(help="Only problems with these numbers of actions, e.g. 2,3.")
    ] = None,
    limit: Annotated[int | None, typer.Option(help="Only the first N problems.")] = None,
    seed: Annotated[
        int, typer.Option(help="Seed of the state sampling; another seed is another run.")
    ] = 0,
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
        specs = [ExperimentSpec(domain, llm, m, artifacts_from, jev, seed) for m in methods]
        runners = [_runner(workspace, spec, name, selection) for spec in specs]
        if dry_run:
            for runner in runners:
                _print_preview(workspace, runner)
            return
        unfinished = sum(_execute(workspace, runner, workers) for runner in runners)
        evaluations = [_evaluate_and_save(workspace, runner.run_directory) for runner in runners]
    _print_results(evaluations, markdown=False)
    if unfinished:
        console.print(f"[yellow]{unfinished} problems are unfinished; run again to retry them.")
        raise typer.Exit(1)


@app.command()
def evaluate(context: typer.Context, runs: RunPaths, markdown: Markdown = False) -> None:
    """Score runs again from their saved answers (no LLM calls)."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        evaluations = [_evaluate_and_save(workspace, run) for run in _find_runs(runs)]
    _print_results(evaluations, markdown)


@app.command()
def compare(
    context: typer.Context,
    runs: RunPaths,
    reference: Annotated[
        Path | None,
        typer.Option(
            help=(
                "Compare every run against this one (one of the run directories given), not"
                " against every other."
            )
        ),
    ] = None,
    variant: Annotated[
        str | None,
        typer.Option(help="Only this variant; default: those every run has."),
    ] = None,
    split_by: Annotated[
        str | None,
        typer.Option(
            help=(
                "Product id, e.g. peach: also compare on the problems with it and on those without."
            )
        ),
    ] = None,
    stability: Annotated[
        bool,
        typer.Option(help="Also say how often the two halves of each run's rankings agree."),
    ] = False,
    markdown: Markdown = False,
) -> None:
    """Compare runs on the problems they share: paired accuracy differences and their tests."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        found = _find_runs(runs)
        evaluations = [_latest_evaluation(workspace, run) for run in found]
        against = _position_of(found, reference) if reference else None
        tables = [
            *comparison_tables(evaluations, against, variant),
            *seed_tables(found, evaluations, variant),
            *(
                split_tables(
                    evaluations,
                    product_ids_by_problem(load_domain(workspace, evaluations[0].domain)),
                    split_by,
                    against,
                    variant,
                )
                if split_by
                else []
            ),
            *(stability_tables(found, evaluations) if stability else []),
        ]
    _print_tables(tables, markdown)
    if markdown:
        console.print(
            _reproduce(
                "compare",
                *runs,
                *_flags(
                    reference=reference, variant=variant, split_by=split_by, stability=stability
                ),
                "--markdown",
            ),
            markup=False,
            soft_wrap=True,
        )


@app.command()
def report(context: typer.Context, runs: RunPaths, markdown: Markdown = False) -> None:
    """Results table of runs, from their saved metrics when those are up to date."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        evaluations = [_latest_evaluation(workspace, run) for run in _find_runs(runs)]
    _print_results(evaluations, markdown)
    if markdown:
        console.print(_reproduce("report", *runs, "--markdown"), markup=False, soft_wrap=True)


@app.command()
def forecast(
    context: typer.Context,
    domain: Domain,
    llm: Llm,
    uniform: Annotated[
        bool, typer.Option(help="Also make equal probabilities over the values.")
    ] = False,
    jev: Annotated[
        str | None,
        typer.Option("--jev", "-j", help="Also forecast probabilities with this Jev preset."),
    ] = None,
) -> None:
    """Steps 1-2 of DeLLMa: summarize the report and forecast the state, if not done yet."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        domain_config, llm_config = load_domain(workspace, domain), load_llm(workspace, llm)
        jev_config = load_jev(workspace, jev) if jev else None
        asyncio.run(_forecast(workspace, domain_config, llm_config, uniform, jev_config))
    console.print(
        f"Artifacts are in {workspace.artifacts_dir(domain_config.name, llm_config.name)}"
    )


@app.command("forecast-table")
def forecast_table(
    context: typer.Context,
    domain: Domain,
    llm: Llm,
    problem: Annotated[
        str | None,
        typer.Option(
            "--problem",
            "-p",
            help="Limit the columns to one problem's variables; default: all variables.",
        ),
    ] = None,
    jev: Annotated[
        str | None,
        typer.Option(
            "--jev",
            "-j",
            help=(
                "Presets in configs/jevs, whose cached forecasts to show; several separated"
                " by commas."
            ),
        ),
    ] = None,
    stable_band: Annotated[
        float | None,
        typer.Option(
            "--stable-band",
            help=(
                "A realized price/yield change within ± this share is called stable; default:"
                " the domain's."
            ),
        ),
    ] = None,
    image: Annotated[
        Path | None,
        typer.Option("--image", help="Save a histogram grid as this PNG instead of printing."),
    ] = None,
) -> None:
    """Compare cached state forecasts and the realized state for one problem (no LLM calls)."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        loaded = load_forecast_table(
            workspace,
            domain,
            llm,
            problem,
            jev_name=_split(jev),
            stable_band=stable_band,
        )
        if image:
            plot_forecast_table(loaded, image)
            console.print(image)
            return
    console.print(markdown_forecast_table(loaded), markup=False, soft_wrap=True)
    console.print(
        _reproduce(
            "forecast-table",
            *_flags(domain=domain, llm=llm, problem=problem, jev=jev, stable_band=stable_band),
        ),
        markup=False,
        soft_wrap=True,
    )


@app.command()
def rules(
    context: typer.Context,
    domain: Domain,
    llm: Llm,
    jev: Annotated[
        str | None,
        typer.Option(
            "--jev",
            "-j",
            help=(
                "Cached forecasts of these presets in configs/jevs to read too, separated by"
                " commas."
            ),
        ),
    ] = None,
    stable_band: Annotated[
        float | None,
        typer.Option(
            "--stable-band",
            help=(
                "A realized price/yield change within this share is stable for the rules on"
                " directions; default: the domain's."
            ),
        ),
    ] = None,
    markdown: Markdown = False,
) -> None:
    """Score decision rules that ask no LLM on every problem of a domain."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        title, header, rows = accuracy_table(
            rules_of(workspace, domain, llm, _split(jev), stable_band), workspace, domain
        )
    _print_tables([(title, header, rows)], markdown)
    if markdown:
        console.print(
            _reproduce(
                "rules",
                *_flags(domain=domain, llm=llm, jev=jev, stable_band=stable_band),
                "--markdown",
            ),
            markup=False,
            soft_wrap=True,
        )


@app.command()
def rankings(
    context: typer.Context,
    runs: RunPaths,
    forecasts: Annotated[
        str | None,
        typer.Option(
            help=(
                "Cached forecasts whose probabilities also decide on every table, separated by"
                " commas: llm, uniform, jev, oracle, shuffled-N or another Jev preset."
            )
        ),
    ] = None,
    jev: Annotated[
        str | None,
        typer.Option(
            help="The Jev preset that jev, oracle and shuffled-N name when a run has none."
        ),
    ] = None,
    kept: Annotated[
        str | None,
        typer.Option(
            help=(
                "Keep only this many situations per action and seed, drawn at random, and say"
                " what the tables then decide: separated by commas, e.g. 4,8,16."
            )
        ),
    ] = None,
    variant: Annotated[
        str | None, typer.Option(help="Only this variant; default: those every run has.")
    ] = None,
    split_by: Annotated[
        str | None,
        typer.Option(
            help="Product id, e.g. peach: also on the problems with it and on those without."
        ),
    ] = None,
    markdown: Markdown = False,
) -> None:
    """Read what DeLLMa runs' saved rankings are worth (no LLM calls): the situations in their
    tables, what weighing them differently decides, other forecasts' probabilities on the same
    tables, what fewer situations decide, and how consistent the ranker was."""
    workspace: Workspace = context.obj
    with _reporting_user_errors():
        found = _find_runs(runs)
        tables = load_tables(workspace, found, jev)
        domain = found[0].load_config().domain
        products = product_ids_by_problem(domain)
        out = [situation_table(tables)]
        for name in table_variants(tables, variant):
            seeds = seed_table(tables, name)
            out += [
                *([seeds] if seeds[2] else []),
                *weighing_tables(tables, name, split_by, products),
                *reweighing_tables(tables, _split(forecasts), name, split_by, products),
                *thinning_tables(tables, name, _kept(kept), split_by=split_by, products=products),
                comparison_table(tables, name),
                agreement_table(tables, name),
            ]
    _print_tables(out, markdown)
    if markdown:
        console.print(
            _reproduce(
                "rankings",
                *runs,
                *_flags(
                    forecasts=forecasts,
                    jev=jev,
                    kept=kept,
                    variant=variant,
                    split_by=split_by,
                ),
                "--markdown",
            ),
            markup=False,
            soft_wrap=True,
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
    default = spec.method if spec.seed == 0 else f"{spec.method}+seed={spec.seed}"
    run_directory = RunDirectory.of(workspace, config, name or default)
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


async def _forecast(
    workspace: Workspace,
    domain: DomainConfig,
    llm: LLMConfig,
    uniform: bool,
    jev: JevConfig | None,
) -> None:
    async with aclosing(OpenAILLMs(llm, workspace.env_file)) as llms:
        await Forecaster(workspace, domain, llm.name, llms).forecast(
            with_beliefs=True, uniform=uniform
        )
        if jev is not None:
            jevs = partial(Jev, jev, env_file=workspace.env_file)
            await Forecaster(workspace, domain, llm.name, llms, jevs).forecast(with_beliefs=True)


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
        f"up to {preview.llm_calls} calls"
    )
    for path in preview.missing_artifacts:
        console.print(f"  will first generate {_relative(workspace, path)}")


def _print_tables(tables: list[TableData], markdown: bool) -> None:
    for title, header, rows in tables:
        if markdown:
            console.print(analysis_markdown(title, header, rows), markup=False, soft_wrap=True)
        else:
            console.print(analysis_table(title, header, rows))


def _reproduce(command: str, *arguments: object) -> str:
    """The Markdown block that repeats a command."""
    return "\n".join(
        [
            "",
            "## Reproduce",
            "",
            "```bash",
            "cd DeLLMa",
            f".venv/bin/dellma {command} \\",
            "  " + " ".join(str(argument) for argument in arguments),
            "```",
        ]
    )


def _flags(**options: object) -> list[str]:
    """The options of a command out of the values it received; None and False make none."""
    flags = []
    for name, value in options.items():
        if value is None or value is False:
            continue
        flags.append(f"--{name.replace('_', '-')}")
        if value is not True:
            flags.append(str(value))
    return flags


def _position_of(runs: list[RunDirectory], path: Path) -> int:
    positions = [i for i, run in enumerate(runs) if run.path.resolve() == path.resolve()]
    if len(positions) != 1:
        raise ComparisonError("--reference must be one of the run directories being compared")
    return positions[0]


def _relative(workspace: Workspace, path: Path) -> str:
    return (
        str(path.relative_to(workspace.root)) if path.is_relative_to(workspace.root) else str(path)
    )


def _print_results(evaluations: list[RunEvaluation], markdown: bool) -> None:
    if markdown:
        console.print(results_markdown(evaluations), markup=False, soft_wrap=True)
    else:
        console.print(results_table(evaluations))
    for evaluation in evaluations:
        for title, header, rows in analysis_tables(evaluation):
            if markdown:
                console.print(analysis_markdown(title, header, rows), markup=False, soft_wrap=True)
            else:
                console.print(analysis_table(title, header, rows))


def _parse_sizes(sizes: str | None) -> frozenset[int] | None:
    return frozenset(int(size) for size in sizes.split(",")) if sizes else None


def _split(names: str | None) -> list[str]:
    return [name.strip() for name in names.split(",")] if names else []


def _kept(sizes: str | None) -> list[int]:
    try:
        return [int(size) for size in _split(sizes)]
    except ValueError:
        raise RankingsError(
            f"--kept takes whole numbers, separated by commas; got {sizes!r}"
        ) from (None)


@contextmanager
def _reporting_user_errors() -> Iterator[None]:
    try:
        yield
    except USER_ERRORS as error:
        console.print(f"[red]error:[/] {error}")
        raise typer.Exit(2) from error
