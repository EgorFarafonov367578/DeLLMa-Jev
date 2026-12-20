"""The saved rankings of DeLLMa runs read again: the weights, the pooling over seeds, the tables."""

import numpy as np
import pytest
from typer.testing import CliRunner

from dellma import cli
from dellma.answers import RankingAnswer
from dellma.beliefs import Marginal
from dellma.methods.dellma import (
    DeLLMaConfig,
    DeLLMaRecord,
    JevForecasting,
    LLMForecasting,
    OracleJevForecasting,
    ShuffledJevForecasting,
    UniformForecasting,
)
from dellma.methods.utility import AggregationConfig, decide_by_expected_utility
from dellma.problem import Action, DecisionProblem, Product
from dellma.rankings import (
    EQUAL,
    RUN,
    RankingsError,
    Table,
    Tables,
    agreement_table,
    by_probability,
    compared_of,
    comparison_table,
    decisions_of,
    every_situation_equal,
    power_weights,
    reweighing_tables,
    sampler_name,
    seed_table,
    situation_table,
    table_variants,
    thinning_tables,
    weighing_tables,
)
from dellma.report import MISSING
from dellma.sampling import SamplingPlan, StateActionSample

from .conftest import FakeLLM

AGRICULTURE = ("-d", "agriculture-2021", "-l", "qwen3.7-flash")
PAIRS = AggregationConfig(comparisons="rank2pairs", alpha=1e-3)
APPLE = Product("apple", "apple")
PEACH = Product("peach", "peach")
PROBLEM = DecisionProblem(
    (APPLE, PEACH),
    (Action(0, APPLE, "Action 1. apple"), Action(1, PEACH, "Action 2. peach")),
    {"weather": "the weather"},
)
FORECASTS = {
    "llm": {"weather": Marginal(("fair", "poor"), (0.5, 0.5))},
    "uniform": {"weather": Marginal(("fair", "poor"), (0.5, 0.5))},
    "jev": {"weather": Marginal(("fair", "poor"), (0.75, 0.25))},
    "oracle": {"weather": Marginal(("fair", "poor"), (1.0, 0.0))},
    "nowhere": {"climate": Marginal(("fair", "poor"), (0.5, 0.5))},
    "drought": {"weather": Marginal(("drought",), (1.0,))},
}
NAME = "test-llm · a-run, from {}"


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


def table(
    situations: list[str],
    minibatches: list[list[int]],
    orders: list[list[int]],
    sampler: str = "jev",
) -> Table:
    """A two-action problem with one state variable: situation i is sample 2i with apple and
    sample 2i + 1 with peach. `orders[i]` ranks the samples of `minibatches[i]` from the most to
    the least preferred. Peach is the best action."""
    samples = [
        StateActionSample(state={"weather": situation}, action=action)
        for situation in situations
        for action in (0, 1)
    ]
    rankings = [
        RankingAnswer(
            decision="State-Action Pair 1",
            rank=[batch.index(sample) + 1 for sample in order],
            explanation="",
        )
        for batch, order in zip(minibatches, orders, strict=True)
    ]
    record = DeLLMaRecord(
        plan=SamplingPlan(samples=samples, batches=[list(batch) for batch in minibatches]),
        rankings=rankings,
    )
    return Table(PROBLEM, record, [0.0, 1.0], sampler, FORECASTS[sampler], FORECASTS.__getitem__)


def group(*members: Table, sampler: str = "jev") -> Tables:
    return Tables(
        "test-llm · a-run",
        ", ".join(str(seed) for seed in range(len(members))),
        sampler,
        {"pairs": PAIRS},
        {PROBLEM.id: list(members)},
        {PROBLEM.id: PROBLEM},
    )


def decided(tables: Tables, weighing, name: str = RUN):
    return decisions_of(tables, "pairs", weighing, name).outcomes[PROBLEM.id]


def test_weights_follow_a_power_of_the_probability():
    logged = np.log([0.5, 0.25, 0.5])
    assert power_weights(logged, 0.0) == pytest.approx([1, 1, 1])
    assert power_weights(logged, 1.0) == pytest.approx([1, 0.5, 1])
    assert power_weights(logged, -0.5) == pytest.approx([np.sqrt(0.5), 1, np.sqrt(0.5)])
    ruled_out = np.array([np.log(0.25), -np.inf])
    assert power_weights(ruled_out, 1.0) == pytest.approx([1, 0])
    assert power_weights(ruled_out, -1.0) == pytest.approx([1, 0])  # whatever the power
    assert power_weights(np.array([-np.inf, -np.inf]), 1.0) == pytest.approx([0, 0])


def test_the_forecast_a_run_sampled_from_is_named_by_its_config():
    aggregations = {"pairs": PAIRS}
    for forecasting, name in (
        (LLMForecasting(), "llm"),
        (UniformForecasting(), "uniform"),
        (JevForecasting(), "jev"),
        (OracleJevForecasting(), "oracle"),
        (ShuffledJevForecasting(draw=2), "shuffled-2"),
    ):
        config = DeLLMaConfig(forecasting=forecasting, aggregations=aggregations)
        assert sampler_name(config) == name


def test_a_table_knows_its_situations_and_their_probabilities():
    # the ranker prefers apple, and most with poor weather
    ranks = table(["fair", "fair", "poor"], [[0, 2, 4, 1, 3, 5]], [[4, 0, 2, 1, 3, 5]])
    assert ranks.situations() == [
        ("fair",),
        ("fair",),
        ("fair",),
        ("fair",),
        ("poor",),
        ("poor",),
    ]
    assert every_situation_equal(ranks) == pytest.approx([0.25] * 4 + [0.5] * 2)
    assert ranks.log_probabilities("jev") == pytest.approx(np.log([0.75] * 4 + [0.25] * 2))
    assert ranks.log_probabilities("oracle")[4] == -np.inf
    assert ranks.log_probabilities("llm") == pytest.approx(np.log([0.5] * 6))
    with pytest.raises(RankingsError, match="no state variable"):
        ranks.log_probabilities("nowhere")
    with pytest.raises(RankingsError, match="regenerated after the run"):
        ranks.log_probabilities("drought")
    with pytest.raises(RankingsError, match="rules out"):
        table(["poor"], [[0, 1]], [[1, 0]], sampler="oracle")


def test_the_forecast_a_run_sampled_from_is_not_the_one_read_under_its_name():
    # -j names another preset: "jev" then reads that one, and is not the run's own forecast any more
    ranks = table(["fair", "poor"], [[0, 1, 2, 3]], [[1, 0, 2, 3]])
    ranks.forecast_of = lambda name: FORECASTS["llm"]
    assert ranks.sampled == pytest.approx(np.log([0.75, 0.75, 0.25, 0.25]))
    assert ranks.log_probabilities("jev") == pytest.approx(np.log([0.5] * 4))
    assert by_probability(0.0)(ranks) == pytest.approx([1, 1, 1, 1])  # the run itself
    assert by_probability(1.0)(ranks) == pytest.approx([1, 1, 1 / 3, 1 / 3])  # squared
    assert by_probability(1.0, "jev")(ranks) == pytest.approx([1 / 3, 1 / 3, 1, 1])


def test_weighing_the_situations_differently_can_change_the_decision():
    # with poor weather the ranker prefers apple by a lot (its two best pairs), with fair weather
    # peach by a little (one good pair); the mixed batch starts with a poor-weather apple pair,
    # then a fair-weather peach pair, then the other poor-weather apple pair
    ranks = table(
        ["fair", "fair", "poor", "poor"],
        [[0, 1, 2, 3], [4, 5, 6, 7], [1, 4, 6, 5]],
        [[1, 0, 3, 2], [4, 6, 5, 7], [6, 1, 4, 5]],
    )
    plain = decide_by_expected_utility(
        [sample.action for sample in ranks.samples],
        ranks.record.plan.batches,
        [ranking.rank for ranking in ranks.record.rankings],
        2,
        PAIRS,
    ).action
    assert decided(group(ranks), by_probability(0.0)).chosen == plain == 0  # poor weather weighs in
    assert (
        decided(group(ranks), by_probability(1.0)).chosen == 1
    )  # squared: fair weather carries it
    assert decided(group(ranks), by_probability(-0.5)).chosen == 0
    assert decided(group(ranks), every_situation_equal).chosen == 0
    assert decided(group(ranks), by_probability(0.0)).correct is False
    # another forecast's probabilities: the oracle rules the poor weather out
    llm = group(ranks, sampler="llm")
    assert decided(llm, by_probability(1.0, "oracle")).chosen == 1
    assert decided(llm, by_probability(1.0, "uniform")).chosen == plain


def test_runs_that_differ_by_the_seed_are_pooled():
    # seed 0 prefers peach with fair weather, seed 1 apple in both; peach is the best action
    first = table(["fair", "poor"], [[0, 1, 2, 3]], [[1, 0, 2, 3]])
    second = table(["fair", "poor"], [[0, 1, 2, 3]], [[2, 3, 0, 1]])
    one, other = group(first), group(second)
    seed = seed_table([one, group(first, second), group(first, first, second)], "pairs")
    assert (
        seed[0]
        == "pairs: the same tables run again with another seed; problems right in k of the seeds"
    )
    assert seed[1] == [
        "Table sampled from",
        "Seeds",
        "Same action in every seed, %",
        "Right in 0",
        "Right in 1",
        "Right in 2",
        "Right in 3",
    ]
    assert seed[2] == [
        # peach in one seed and apple in the other
        ["test-llm · a-run (seeds 0, 1), from jev", "0, 1", "0.0", "0", "1", "0", MISSING],
        ["test-llm · a-run (seeds 0, 1, 2), from jev", "0, 1, 2", "0.0", "0", "0", "1", "0"],
    ]
    assert seed_table([one], "pairs")[2] == []  # one seed: nothing to compare
    pooled = decided(group(first, second), by_probability(0.0))
    assert pooled.utilities == pytest.approx(
        0.5
        * (
            np.array(decided(one, by_probability(0.0)).utilities)
            + np.array(decided(other, by_probability(0.0)).utilities)
        )
    )
    assert decided(group(first, first), by_probability(0.0)) == decided(one, by_probability(0.0))
    assert list(group(first, second).by_problem) == [PROBLEM.id]  # one problem, not two
    assert group(first).name == NAME.format("jev")
    assert group(first, second).name == "test-llm · a-run (seeds 0, 1), from jev"
    assert table_variants([group(first), group(first, sampler="uniform")]) == ["pairs"]
    assert table_variants([group(first)], "pairs") == ["pairs"]


def test_the_tables_weigh_reweigh_and_split():
    ranks = table(["fair", "fair", "poor"], [[0, 2, 4, 1, 3, 5]], [[4, 0, 2, 1, 3, 5]], "uniform")
    tables = [group(ranks, sampler="uniform")]
    situation = situation_table(tables)
    assert situation[0] == "Situations per action in the tables (means over problems)"
    assert situation[1] == [
        "Table sampled from",
        "Samples",
        "Distinct situations",
        "Effective situations",
    ]
    # three samples per action, the fair weather one twice: (2 + 1)^2 / (2^2 + 1) situations count
    assert situation[2] == [[NAME.format("uniform"), "3.0", "2.0", "1.8"]]
    products = {PROBLEM.id: ["apple", "peach"]}
    accuracy, against, differences, with_apple, _, without_apple, _ = weighing_tables(
        tables, "pairs", "apple", products
    )
    assert against[0].startswith("pairs: the tables as runs, seeds pooled, against each other;")
    assert against[1] == ["A", "B", "Difference", "Only A / only B right"]
    assert against[2] == []  # one table: nothing to compare
    twice = weighing_tables(tables * 2, "pairs", products=products)[1]
    assert twice[2] == [[NAME.format("uniform")] * 2 + ["+0.0 [+0.0; +0.0], p 1.000", "0/0"]]
    assert accuracy[0] == (
        "pairs: the same tables, their situations weighed differently; accuracy on the 1 problems "
        "every table has"
    )
    assert accuracy[1] == [
        "Table sampled from",
        "Sharper: squared",
        RUN,
        "Flatter: square root",
        EQUAL,
    ]
    cells = accuracy[2][0]
    assert cells[0] == NAME.format("uniform")
    assert len(set(cells[1:])) == 1  # a uniform forecast has nothing to sharpen or to flatten
    assert differences[1] == [
        "Table sampled from",
        "Sharper: squared - run",
        "Flatter: square root - run",
        f"{EQUAL} - run",
    ]
    assert differences[2][0][1:] == ["+0.0 [+0.0; +0.0], p 1.000"] * 3
    assert with_apple[0] == "pairs: situations weighed differently, problems with apple"
    assert without_apple[2] == [[NAME.format("uniform"), *([MISSING] * 4)]]
    other = reweighing_tables(tables, ["uniform", "llm"], "pairs", "apple", products)
    assert other[0][0] == (
        "pairs: another forecast's probabilities on the same tables; accuracy (effective sample "
        "size) on the 1 problems every table has"
    )
    assert other[0][1] == ["Table sampled from", "Decided with uniform", "Decided with llm"]
    assert all(cell.endswith("(3.0)") for cell in other[0][2][0][1:])  # every sample counts
    against = (
        "pairs: another forecast's probabilities on the same tables, against the table sampled "
        "from the deciding forecast; pp [95% CI]; exact test, Holm within a column"
    )
    # the llm forecast is the uniform one here: the table is the reference in both columns
    assert other[1] == (against, other[0][1], [[NAME.format("uniform"), MISSING, MISSING]])
    assert other[2][0] == "pairs: other forecasts' probabilities, problems with apple"
    assert other[3][0] == (
        "pairs: other forecasts' probabilities, against the table sampled from the deciding "
        "forecast, problems with apple"
    )
    assert other[5][2] == [[NAME.format("uniform"), MISSING, MISSING]]  # no problem without apple
    # the uniform table decides for peach under any weights; one sampled from jev, for apple
    peach = group(
        table(["fair", "poor"], [[0, 1, 2, 3]], [[1, 0, 3, 2]], "uniform"), sampler="uniform"
    )
    apple = group(table(["fair", "poor"], [[0, 1, 2, 3]], [[0, 1, 2, 3]]), sampler="jev")
    foreign = reweighing_tables([peach, apple], ["uniform", "jev"], "pairs")
    assert foreign[1][2] == [
        [NAME.format("uniform"), MISSING, "+100.0 [+100.0; +100.0], p 1.000"],
        [NAME.format("jev"), "-100.0 [-100.0; -100.0], p 1.000", MISSING],
    ]
    assert reweighing_tables(tables, [], "pairs") == []
    assert reweighing_tables([], ["llm"], "pairs") == []
    with pytest.raises(RankingsError, match="is not a product"):
        weighing_tables(tables, "pairs", "grape", products)
    with pytest.raises(RankingsError, match="no variant"):
        decisions_of(tables[0], "top1", by_probability(0.0), RUN)


def test_fewer_situations_carrying_the_decision():
    # poor weather and peach is ranked first twice, so it wins by far; in fair weather apple is
    # preferred, by a little
    ranks = table(
        ["fair", "fair", "poor"],
        [[0, 1, 2, 3, 4, 5]] * 2,
        [[5, 0, 2, 1, 3, 4]] * 2,
        "uniform",
    )
    tables = [group(ranks, sampler="uniform")]
    thinner = thinning_tables(tables, "pairs", [1, 3], draws=2000)
    assert thinner[0][0] == (
        "pairs: the same tables with only some of their situations carrying the decision, per "
        "action and seed, drawn at random; accuracy (mean over 2000 draws) on the 1 problems "
        "every table has"
    )
    assert thinner[0][1] == ["Table sampled from", "1 per action", "3 per action"]
    # one situation per action: peach wins when it draws its poor-weather sample (1 of 3), or when
    # apple draws its poor-weather one and peach a fair-weather one (1/3 of 2/3): 5 of 9 pairs
    assert thinner[0][2][0][0] == NAME.format("uniform")
    assert 53.0 <= float(thinner[0][2][0][1]) <= 58.0
    assert thinner[0][2][0][2] == "100.0"  # the poor weather carries the decision every time
    assert thinner == thinning_tables(tables, "pairs", [1, 3], draws=2000)  # drawn the same again
    products = {PROBLEM.id: ["apple", "peach"]}
    parts = thinning_tables(tables, "pairs", [3], split_by="apple", products=products)
    assert [table[0] for table in parts] == [
        thinner[0][0].replace("2000", "200"),
        "pairs: fewer situations carrying the decision, problems with apple",
        "pairs: fewer situations carrying the decision, problems without apple",
    ]
    assert parts[2][2] == [[NAME.format("uniform"), MISSING]]
    with pytest.raises(RankingsError, match="fewer than the 4 to keep"):
        thinning_tables(tables, "pairs", [4])
    with pytest.raises(RankingsError, match="at least one situation"):
        thinning_tables(tables, "pairs", [0])
    assert thinning_tables(tables, "pairs", []) == []
    assert thinning_tables([], "pairs", [1]) == []


def test_what_the_ranker_was_asked_and_how_consistently():
    # samples 2 and 3 (poor weather, apple and peach) are ranked in both minibatches, once each way
    ranks = table(
        ["fair", "poor", "fair", "fair"],
        [[0, 1, 2, 3], [2, 3, 4, 5]],
        [[0, 1, 2, 3], [3, 2, 4, 5]],
    )
    compared = compared_of([ranks], PAIRS)
    assert compared.pairs == 12  # six pairs per minibatch of four
    assert dict(compared.differing) == {0: 4, 1: 8}
    assert dict(compared.repeated) == {(False, 0): 1}
    assert dict(compared.agreed) == {(False, 0): 0}  # never the same way twice
    assert (compared.rankings, compared.invalid) == (2, 0)
    assert 11 <= compared.reproduced <= 12  # the fit cannot reproduce the pair both ways
    comparison = comparison_table([group(ranks)], "pairs")
    assert comparison[1][1:4] == ["Pairs compared", "Differ in 0", "Differ in 1"]
    assert comparison[2][0][1:8] == ["12", "33.3", "66.7", "0.0", "0.0", "0.0", "0/2"]
    agreement = agreement_table([group(ranks)], "pairs")
    assert agreement[1][1:4] == [
        "Different actions: repeated",
        "same order, differ in 0",
        "same order, differ in 1",
    ]
    assert agreement[2][0][1:4] == ["1.0", "0.0", MISSING]
    assert agreement[2][0][7:9] == ["0.0", MISSING]  # no pair of the same action was repeated
    # a ranking that is no permutation names a pair twice: it is read once, and counted as invalid
    broken = table(["fair", "poor"], [[0, 1, 2]], [[0, 1, 2]])
    broken.record.rankings[0].rank = [2, 2, 1]
    compared = compared_of([broken], PAIRS)
    assert (compared.pairs, compared.invalid) == (3, 1)


def test_rankings_on_the_command_line(dellma, scratch):
    for seed in ([], ["--seed", "1"]):
        run = dellma("run", *AGRICULTURE, "-m", "dellma-uniform", "--limit", "4", *seed)
        assert run.exit_code == 0, run.output
    assert dellma("run", *AGRICULTURE, "-m", "zero-shot", "--limit", "1").exit_code == 0
    runs = scratch.runs_dir / "agriculture-2021" / "qwen3.7-flash"
    result = dellma(
        "rankings",
        str(runs / "dellma-uniform"),
        str(runs / "dellma-uniform+seed=1"),
        "--forecasts",
        "uniform,llm",
        "--variant",
        "pairs",
        "--kept",
        "8,32",
        "--split-by",
        "apple",
        "--markdown",
    )
    assert result.exit_code == 0, result.output
    pooled = "qwen3.7-flash · dellma-uniform (seeds 0, 1), from uniform"
    rows = [line for line in result.output.splitlines() if line.startswith(f"| {pooled} |")]
    situations = [cell.strip() for cell in rows[0].split("|")[2:-1]]
    assert situations[0] == "64.0"
    assert all(55 <= float(cell) <= 64 for cell in situations[1:])  # few situations sampled twice
    assert rows[1].split("|")[1:4] == [f" {pooled} ", " 0, 1 ", " 25.0 "]  # the seeds
    accuracies = [cell.strip() for cell in rows[2].split("|")[2:-1]]
    assert len(accuracies) == 4 and len(set(accuracies)) == 1  # nothing to sharpen or to flatten
    assert rows[6].split("|")[2].strip().endswith("(64.0)")  # decided with the uniform forecast
    assert rows[7].split("|")[2:-1] == [f" {MISSING} ", f" {MISSING} "]  # the reference table
    assert "against the table sampled from the deciding forecast" in result.output
    thinner = [cell.strip() for cell in rows[12].split("|")[2:-1]]  # after the split tables
    assert len(thinner) == 2 and all(0 <= float(cell) <= 100 for cell in thinner)  # --kept 8,32
    assert rows[13].split("|")[1] == f" {pooled} " and rows[16].split("|")[1] == f" {pooled} "
    assert "--kept 8,32" in result.output
    assert "--split-by apple --markdown\n```" in result.output  # the block repeats it as run
    broken = dellma("rankings", str(runs / "dellma-uniform"), "--kept", "many")
    assert broken.exit_code == 2 and "whole numbers" in broken.output
    assert "problems with apple" in result.output
    assert "Decided with uniform | Decided with llm |" in result.output
    assert "what the ranker was asked" in result.output
    assert "a comparison made twice" in result.output
    assert ".venv/bin/dellma rankings" in result.output
    not_dellma = dellma("rankings", str(runs / "zero-shot"))
    assert not_dellma.exit_code == 2
    assert "is not a DeLLMa run" in not_dellma.output
    unknown = dellma("rankings", str(runs / "dellma-uniform"), "--forecasts", "jev")
    assert unknown.exit_code == 2
    assert "name it with --jev" in unknown.output
    single = dellma("rankings", str(runs / "dellma-uniform"), "--markdown")
    assert single.exit_code == 0, single.output
    assert "another seed" not in single.output and "\n### \n" not in single.output
