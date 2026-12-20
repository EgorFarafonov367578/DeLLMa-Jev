"""Realized state outcomes, and how an outcome is put on a forecast's value grid."""

import pytest

from dellma.domain import Domain
from dellma.realized import NOT_OBSERVED, RealizedState, RealizedStateError, value_of_change

from .conftest import compose

GRID = ["slight decrease", "no significant change", "increase"]


def test_an_outcome_is_put_on_the_grid_by_its_direction():
    assert value_of_change(0.23, GRID, 0.05) == "increase"
    assert value_of_change(-0.23, GRID, 0.05) == "slight decrease"
    assert value_of_change(-0.045, GRID, 0.05) == "no significant change"
    assert value_of_change(-0.045, GRID, 0.03) == "slight decrease"


def test_between_values_of_one_direction_the_size_of_the_change_decides():
    wider = ["stable to slight increase", "significant increase", "decrease"]
    assert value_of_change(0.133, wider, 0.05) == "stable to slight increase"
    assert value_of_change(0.30, wider, 0.05) == "significant increase"
    # without a word about the size, every candidate fits and the first one is taken
    plain = ["moderate increase", "sharp increase"]
    assert value_of_change(0.30, plain, 0.05) == "moderate increase"


def test_an_outcome_no_value_can_stand_for_is_none():
    grid = ["slight increase", "significant increase", "decrease"]
    assert value_of_change(0.03, grid, 0.05) is None


def test_the_changes_come_from_the_two_seasons(workspace):
    config = compose(workspace)
    variables = Domain(config.domain).full_problem().state_variables
    realized = RealizedState.load(workspace, config.domain, variables)
    assert realized.changes["climate condition"] is None
    assert realized.changes["apple price change"] == pytest.approx(0.3 / 0.244 - 1)
    assert realized.label("apple price change") == "+23.0% (increase)"
    assert realized.label("apple yield change") == "-5.3% (decrease)"
    assert realized.label("avocado yield change") == "+3.5% (stable)"
    assert realized.label("climate condition") == NOT_OBSERVED
    assert realized.value("apple price change", GRID) == "increase"
    assert realized.value("apple yield change", GRID) == "slight decrease"
    assert realized.value("climate condition", ["drought"]) is None
    # the actual grid of qwen3.7-flash has no stable value for the apple yield
    apple_yield = ["slight increase", "significant increase", "decrease"]
    assert realized.value("apple yield change", apple_yield) == "decrease"
    assert realized.value("apple yield change", apple_yield, 0.075) is None


def test_other_domains_have_no_realized_state(workspace):
    config = compose(workspace, domain="stocks-2023-12")
    with pytest.raises(RealizedStateError, match="only for agriculture-2021"):
        RealizedState.load(workspace, config.domain, ["economic health"])
