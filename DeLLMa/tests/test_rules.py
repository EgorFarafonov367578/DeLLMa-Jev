"""Decision rules that ask no LLM: how a label's direction is read, how ties count, and what the
rules are worth on the agriculture domain."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from dellma import cli
from dellma.config import load_domain
from dellma.datasets import read_crop_statistics
from dellma.domain import Domain
from dellma.forecast_table import ActualOutcome, ForecastRow, ForecastTable
from dellma.ground_truth import build_ground_truth
from dellma.realized import RealizedState, direction
from dellma.rules import Rule, direction_rules, expected_accuracy, statistics_rules


def test_a_label_says_which_way_a_change_goes():
    assert direction("increase") == 1.0
    assert direction("slight decrease") == -1.0
    assert direction("stable to slight increase") == 0.5
    assert direction("no significant change") == 0.0
    assert direction("drought") == 0.0


def test_ties_are_split_evenly(workspace):
    domain = load_domain(workspace, "agriculture-2021")
    problems = Domain(domain).problems()
    truth = build_ground_truth(domain.ground_truth, workspace)
    blind = Rule("blind", "nothing", lambda problem: [0.0] * problem.size)
    random_choice = 100 * sum(1 / problem.size for problem in problems) / len(problems)
    assert expected_accuracy(blind, problems, truth) == pytest.approx(random_choice)


def test_what_the_statistics_alone_are_worth(workspace):
    domain = load_domain(workspace, "agriculture-2021")
    problems = Domain(domain).problems()
    truth = build_ground_truth(domain.ground_truth, workspace)
    rules = statistics_rules(
        read_crop_statistics(workspace.resolve(domain.context.statistics)),
        read_crop_statistics(workspace.resolve(domain.ground_truth.statistics)),
    )
    accuracies = {rule.name: round(expected_accuracy(rule, problems, truth), 1) for rule in rules}
    assert accuracies == {
        "first action": 8.3,
        "report season's revenue": 37.5,
        "largest revenue change": 33.3,
        "next season's price x report season's yield": 83.3,
        "report season's price x next season's yield": 27.5,
    }


def test_direction_rules_follow_the_most_likely_values(workspace):
    domain = load_domain(workspace, "agriculture-2021")
    apple_peach = Domain(domain).problem(
        [product for product in domain.products if product.id in ("apple", "peach")]
    )
    forecast = {
        "apple price change": {"increase": 0.7, "decrease": 0.3},
        "apple yield change": {"decrease": 0.6, "increase": 0.4},
        "peach price change": {"stable to slight increase": 0.9, "decrease": 0.1},
        "peach yield change": {"increase": 1.0, "decrease": 0.0},
    }
    table = ForecastTable(
        variables={},
        rows=[
            ForecastRow("jev", forecast),
            ForecastRow("uniform", {v: dict.fromkeys(p, 1 / len(p)) for v, p in forecast.items()}),
        ],
        actual=ActualOutcome({}, {}, (Path("report.csv"), Path("next.csv"))),
        context={},
    )
    realized = RealizedState(
        {
            "apple price change": 0.23,
            "apple yield change": -0.053,
            "peach price change": 0.168,
            "peach yield change": -0.058,
        },
        (Path("report.csv"), Path("next.csv")),
    )
    rules = {rule.name: rule for rule in direction_rules(table, realized, 0.05)}
    assert list(rules) == [
        "realized directions",
        "directions jev calls most likely",
    ]  # the uniform forecast has no most likely value
    # realized: the price up and the yield down is 0 for both crops
    assert rules["realized directions"].scoring(apple_peach) == [0.0, 0.0]
    # jev: apple +1 -1; peach +0.5 (stable to slight increase) +1
    assert rules["directions jev calls most likely"].scoring(apple_peach) == [0.0, 1.5]


def test_rules_on_the_command_line(workspace):
    result = CliRunner().invoke(
        cli.app,
        [
            "--workspace",
            str(workspace.root),
            "rules",
            "-d",
            "agriculture-2021",
            "-l",
            "qwen3.7-flash",
            "-j",
            "jev-1.14",
            "--markdown",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "| first action | 8.3 | nothing |" in result.output
    assert "| realized directions | 43.1 |" in result.output
    assert "| directions Jev (jev-1.14) calls most likely | 55.7 |" in result.output
    assert "--jev jev-1.14 --markdown\n```" in result.output  # the block repeats the command as run
