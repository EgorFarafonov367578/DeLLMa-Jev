"""Runs compared on shared problems: the statistics, and the tables built from evaluations."""

import pytest
from typer.testing import CliRunner

from dellma import cli
from dellma.compare import (
    Decisions,
    compare,
    comparison_tables,
    holm,
    mcnemar_exact,
    random_choice_p_value,
    shared_variants,
    split_tables,
)
from dellma.evaluation import Metrics, ProblemOutcome, RunEvaluation, VariantEvaluation
from dellma.report import MISSING

from .conftest import FakeLLM

AGRICULTURE = ("-d", "agriculture-2021", "-l", "qwen3.7-flash")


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


def evaluation(
    run: str, right: dict[str, bool], variants: tuple[str, ...] = ("pairs", "top1")
) -> RunEvaluation:
    """A finished run on two-action problems; `right` says where its choice is the best one.
    Every variant decides the same."""
    outcomes = [
        ProblemOutcome(
            problem_id=problem_id,
            size=2,
            chosen=0 if is_right else 1,
            optimal=0,
            utilities=[1.0, 0.5],
            normalized_utility=100.0 if is_right else 50.0,
        )
        for problem_id, is_right in right.items()
    ]
    return RunEvaluation(
        run=run,
        domain="agriculture-2021",
        llm="test",
        finished_problems=len(outcomes),
        total_problems=len(outcomes),
        variants=[
            VariantEvaluation(
                variant=variant,
                overall=Metrics.of(outcomes),
                by_size={2: Metrics.of(outcomes)},
                outcomes=outcomes,
            )
            for variant in variants
        ],
        diagnostics={},
        usage=None,
    )


def outcomes_of(run: RunEvaluation, variant: str = "pairs") -> dict[str, ProblemOutcome]:
    return {o.problem_id: o for v in run.variants if v.variant == variant for o in v.outcomes}


def test_the_exact_test_counts_the_one_sided_outcomes():
    assert mcnemar_exact(0, 10) == pytest.approx(2 / 1024)
    assert mcnemar_exact(10, 0) == pytest.approx(2 / 1024)
    assert mcnemar_exact(5, 5) == 1.0
    assert mcnemar_exact(0, 0) == 1.0


def test_random_choice_gets_a_distribution_of_its_own():
    assert random_choice_p_value([2, 2, 2], 3) == pytest.approx(1 / 8)  # all three right
    assert random_choice_p_value([2, 4], 2) == pytest.approx(1 / 8)
    assert random_choice_p_value([2, 2], 1) == pytest.approx(3 / 4)  # at least one of two
    assert random_choice_p_value([2, 2], 0) == 1.0


def test_holm_keeps_a_family_of_tests_at_five_percent():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert holm([0.5, 0.9]) == [1.0, 1.0]
    assert holm([]) == []


def test_a_comparison_is_made_on_the_problems_both_runs_finished():
    a = Decisions("a", outcomes_of(evaluation("a", {"p1": True, "p2": True, "p3": True})))
    b = Decisions(
        "b", outcomes_of(evaluation("b", {"p1": False, "p2": True, "p3": False, "p4": True}))
    )
    c = compare(a, b)
    assert c.problems == 3  # p4 is not compared: a did not finish it
    assert c.accuracy_a == 100.0
    assert c.accuracy_b == pytest.approx(100 / 3)
    assert c.difference == pytest.approx(200 / 3)
    assert c.interval == pytest.approx((0.0, 100.0))  # the bootstrap of three problems
    assert (c.only_a, c.only_b) == (2, 0)
    assert c.p_value == mcnemar_exact(2, 0) == 0.5
    assert c.same_action == pytest.approx(100 / 3)  # p2 only


def test_runs_without_a_finished_problem_in_common_cannot_be_compared():
    a = Decisions("a", outcomes_of(evaluation("a", {"p1": True})))
    b = Decisions("b", outcomes_of(evaluation("b", {"p2": True})))
    with pytest.raises(ValueError, match="share no problem"):
        compare(a, b)


def test_the_tables_compare_every_pair_or_every_run_against_one():
    a, b, c = (
        evaluation(name, {"p1": ok1, "p2": ok2})
        for name, (ok1, ok2) in [("a", (True, False)), ("b", (False, True)), ("c", (True, True))]
    )
    accuracy, differences = comparison_tables([a, b, c], variant="pairs")
    assert accuracy[0] == "pairs: on the 2 problems every run finished"
    assert [row[2] for row in accuracy[2]] == ["50.0", "50.0", "100.0"]  # accuracy, by run
    assert [row[4] for row in accuracy[2]] == ["0.750", "0.750", "0.250"]  # against random choice
    assert [(row[0], row[1]) for row in differences[2]] == [
        ("test · a/pairs", "test · b/pairs"),
        ("test · a/pairs", "test · c/pairs"),
        ("test · b/pairs", "test · c/pairs"),
    ]
    assert differences[2][1][4] == "-50.0 [-100.0; +0.0]"
    assert differences[2][1][6] == "1.000"  # p (Holm)
    against_b = comparison_tables([a, b, c], reference=1, variant="pairs")[1]
    assert [(row[0], row[1]) for row in against_b[2]] == [
        ("test · b/pairs", "test · a/pairs"),
        ("test · b/pairs", "test · c/pairs"),
    ]


def test_a_difference_can_be_located_in_the_problems_with_one_product():
    a, b = (
        evaluation("a", {"apple-peach": True, "apple-pear": True}),
        evaluation("b", {"apple-peach": False, "apple-pear": True}),
    )
    products = {"apple-peach": ["apple", "peach"], "apple-pear": ["apple", "pear"]}
    accuracy, differences = split_tables([a, b], products, "peach", variant="pairs")
    assert accuracy[1] == ["Run", "with peach", "without peach"]
    assert accuracy[2] == [
        ["test · a/pairs", "100.0 (1)", "100.0 (1)"],
        ["test · b/pairs", "0.0 (1)", "100.0 (1)"],
    ]
    assert differences[2][0][2:] == [
        "+100.0 [+100.0; +100.0]",
        "1.000",
        "1.000",
        "+0.0 [+0.0; +0.0]",
        "1.000",
        "1.000",
    ]
    with pytest.raises(ValueError, match="is not a product of the domain"):
        split_tables([a, b], products, "kiwi")


def test_a_subset_without_a_problem_is_a_dash_not_a_comparison():
    a, b = evaluation("a", {"apple-peach": True}), evaluation("b", {"apple-peach": False})
    products = {"apple-peach": ["apple", "peach"], "apple-pear": ["apple", "pear"]}
    accuracy, differences = split_tables([a, b], products, "pear", variant="pairs")
    # no finished problem has a pear
    assert accuracy[2] == [
        ["test · a/pairs", MISSING, "100.0 (1)"],
        ["test · b/pairs", MISSING, "0.0 (1)"],
    ]
    assert differences[2][0][2:5] == [MISSING] * 3
    assert differences[2][0][5] == "+100.0 [+100.0; +100.0]"


def test_a_run_with_one_variant_stands_in_for_any():
    single = evaluation("single", {"p1": True}, variants=("default",))
    assert shared_variants([single, evaluation("a", {"p1": True})]) == ["pairs", "top1"]
    assert shared_variants([single]) == ["default"]
    assert shared_variants([evaluation("a", {"p1": True}), single], "top1") == ["top1"]
    with pytest.raises(ValueError, match="does not exist"):
        shared_variants([evaluation("a", {"p1": True})], "naive")


def test_compare_on_the_command_line(dellma, scratch):
    for seed in ([], ["--seed", "1"]):
        run = dellma("run", *AGRICULTURE, "-m", "dellma-uniform", "--limit", "4", *seed)
        assert run.exit_code == 0, run.output
    runs = scratch.runs_dir / "agriculture-2021" / "qwen3.7-flash"
    result = dellma(
        "compare",
        str(runs / "dellma-uniform"),
        str(runs / "dellma-uniform+seed=1"),
        "--split-by",
        "apple",
        "--stability",
        "--markdown",
    )
    assert result.exit_code == 0, result.output
    assert "| qwen3.7-flash · dellma-uniform/pairs | 4 |" in result.output
    assert "runs that differ by the seed only" in result.output
    assert "| 0, 1 |" in result.output
    assert "accuracy with apple and without" in result.output
    assert "Same action from either half" in result.output
    assert "--split-by apple --stability --markdown\n```" in result.output  # as run
    against = dellma(
        "compare", str(runs), "--reference", str(runs / "dellma-uniform"), "--markdown"
    )
    assert against.exit_code == 0, against.output
    assert (
        "| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs |"
        in against.output
    )  # the reference is A of every comparison
    nowhere = dellma("compare", str(runs / "dellma-uniform"), "--reference", str(runs / "cot"))
    assert nowhere.exit_code == 2
    assert "one of the run directories" in nowhere.output
