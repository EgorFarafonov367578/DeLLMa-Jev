"""Decision rules that ask no LLM: what there is to get right in a domain without DeLLMa.

A rule scores every action of a problem and takes the best; when several tie, choosing among
them uniformly is assumed. The rules read either the two seasons' statistics (how much knowing
the outcome is worth, and how much the report season alone) or, per price and yield, only a
direction (what following a forecast's most likely words is worth, magnitudes left out).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from dellma.config import load_domain
from dellma.datasets import CropStatistics, leading_number, read_crop_statistics
from dellma.domain import Domain
from dellma.forecast_table import ForecastTable, forecast_table
from dellma.ground_truth import GroundTruth, build_ground_truth
from dellma.problem import DecisionProblem
from dellma.realized import (
    DEFAULT_STABLE_BAND,
    RealizedState,
    category,
    direction,
)
from dellma.report import TableData
from dellma.workspace import Workspace

type Scoring = Callable[[DecisionProblem], Sequence[float]]
"""The score of every action of a problem; the rule takes the highest."""


@dataclass(frozen=True)
class Rule:
    name: str
    reads: str
    """What the rule knows, in a few words."""
    scoring: Scoring


def statistics_rules(
    report_season: dict[str, CropStatistics], next_season: dict[str, CropStatistics]
) -> list[Rule]:
    """Rules on the two seasons' statistics. `next_season` is the outcome, so a rule that reads
    it shows what a perfect forecast of that statistic alone would be worth."""

    def revenue(statistics: dict[str, CropStatistics], product: str) -> float:
        return _price(statistics, product) * _yield(statistics, product)

    def change(product: str) -> float:
        return revenue(next_season, product) / revenue(report_season, product)

    def price_known(product: str) -> float:
        return _price(next_season, product) * _yield(report_season, product)

    def yield_known(product: str) -> float:
        return _price(report_season, product) * _yield(next_season, product)

    return [
        Rule("first action", "nothing", _first_action),
        Rule(
            "report season's revenue",
            "the statistics the report summarizes",
            _by_product(lambda product: revenue(report_season, product)),
        ),
        Rule(
            "largest revenue change",
            "the revenue change from the report season to the next",
            _by_product(change),
        ),
        Rule(
            "next season's price x report season's yield",
            "the outcome's prices, nothing of its yields",
            _by_product(price_known),
        ),
        Rule(
            "report season's price x next season's yield",
            "the outcome's yields, nothing of its prices",
            _by_product(yield_known),
        ),
    ]


def rules_of(
    workspace: Workspace,
    domain_name: str,
    llm_name: str,
    jev_names: Sequence[str] = (),
    stable_band: float | None = None,
) -> list[Rule]:
    """Every rule on a domain with a realized state, with the cached state forecasts of
    `llm_name` and of the `jev_names` presets."""
    domain = load_domain(workspace, domain_name)
    band = stable_band if stable_band is not None else (domain.stable_band or DEFAULT_STABLE_BAND)
    full_problem = Domain(domain).full_problem()
    realized = RealizedState.load(workspace, domain, full_problem.state_variables)
    forecasts = forecast_table(
        workspace, domain_name, llm_name, None, jev_name=list(jev_names), stable_band=band
    )
    return [
        *statistics_rules(
            read_crop_statistics(workspace.resolve(domain.context.statistics)),
            read_crop_statistics(workspace.resolve(domain.ground_truth.statistics)),
        ),
        *direction_rules(forecasts, realized, band),
    ]


def accuracy_table(rules: Sequence[Rule], workspace: Workspace, domain_name: str) -> TableData:
    """The rules' accuracy on every problem of the domain."""
    domain = load_domain(workspace, domain_name)
    problems = Domain(domain).problems()
    return rule_table(rules, problems, build_ground_truth(domain.ground_truth, workspace))


def direction_rules(
    table: ForecastTable, realized: RealizedState, stable_band: float
) -> list[Rule]:
    """A rule for the realized state and one per forecast of `table` whose most likely values
    are unique: an action scores the direction of its product's price change plus that of its
    yield change."""
    realized_directions = _directions(
        lambda variable: _sign(realized.changes[variable], stable_band)
    )
    rules = [
        Rule(
            "realized directions",
            f"the way the price and the yield went (stable within {stable_band:.0%})",
            realized_directions,
        )
    ]
    for row in table.rows:
        most_likely = {
            variable: _most_likely(probabilities)
            for variable, probabilities in row.probabilities.items()
        }
        if any(value is None for value in most_likely.values()):
            continue  # a uniform forecast has no most likely value
        rules.append(
            Rule(
                f"directions {row.name} calls most likely",
                f"{row.name}'s most likely value of every price and yield change",
                _directions(lambda variable, of=most_likely: direction(of[variable])),
            )
        )
    return rules


def expected_accuracy(
    rule: Rule, problems: Sequence[DecisionProblem], ground_truth: GroundTruth
) -> float:
    """Accuracy in percent of taking a best-scoring action, ties split evenly."""
    total = 0.0
    for problem in problems:
        scores = rule.scoring(problem)
        best = {i for i, score in enumerate(scores) if score == max(scores)}
        utilities = ground_truth.utilities(problem.products)
        total += (utilities.index(max(utilities)) in best) / len(best)
    return 100 * total / len(problems)


def rule_table(
    rules: Sequence[Rule], problems: Sequence[DecisionProblem], ground_truth: GroundTruth
) -> TableData:
    rows = [
        [rule.name, f"{expected_accuracy(rule, problems, ground_truth):.1f}", rule.reads]
        for rule in rules
    ]
    return (
        f"Decision rules without an LLM on {len(problems)} problems, accuracy",
        ["Rule", "Accuracy", "Reads"],
        rows,
    )


def _price(statistics: dict[str, CropStatistics], product: str) -> float:
    return leading_number(statistics[product].price_per_unit)


def _yield(statistics: dict[str, CropStatistics], product: str) -> float:
    return leading_number(statistics[product].yield_per_acre)


def _first_action(problem: DecisionProblem) -> Sequence[float]:
    return [1.0, *([0.0] * (problem.size - 1))]


def _by_product(score: Callable[[str], float]) -> Scoring:
    """A rule scoring an action by its product: `score(product)`."""
    return lambda problem: [score(action.product.id) for action in problem.actions]


def _directions(direction_of: Callable[[str], float]) -> Scoring:
    """A rule scoring an action by the directions of its product's two state variables, summed."""
    return _by_product(
        lambda product: (
            direction_of(f"{product} price change") + direction_of(f"{product} yield change")
        )
    )


def _sign(change: float | None, stable_band: float) -> float:
    if change is None:
        return 0.0
    return {"increase": 1.0, "decrease": -1.0, "stable": 0.0}[category(change, stable_band)]


def _most_likely(probabilities: dict[str, float]) -> str | None:
    """The value with the largest probability; None when several share it."""
    best = max(probabilities.values())
    likeliest = [value for value, probability in probabilities.items() if probability == best]
    return likeliest[0] if len(likeliest) == 1 else None
