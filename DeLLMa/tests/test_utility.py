import math

import numpy as np
import pytest

from dellma.methods.utility import (
    AggregationConfig,
    decide_by_expected_utility,
    expected_utilities,
    is_valid_ranking,
    normalize,
    ranked_sample_ids,
)

PAIRS = AggregationConfig(comparisons="rank2pairs", alpha=1e-3)
TOP1 = AggregationConfig(comparisons="one_vs_all", alpha=1e-3)


def test_legacy_repair_mirrors_the_authors_evaluator():
    batch = [10, 11, 12, 13]
    assert ranked_sample_ids(batch, [2, 1, 4, 3], "legacy") == [11, 10, 13, 12]
    assert ranked_sample_ids(batch, [2, 2, 1], "legacy") == [11, 11, 10, 12]
    assert ranked_sample_ids(batch, [0, 9, 1], "legacy") == [13, 10, 11, 12]
    assert ranked_sample_ids(batch, [], "legacy") == []


def test_dedupe_repair_keeps_first_mentions_and_appends_the_rest():
    batch = [10, 11, 12, 13]
    assert ranked_sample_ids(batch, [2, 2, 9, 1], "dedupe") == [11, 10, 12, 13]
    assert ranked_sample_ids(batch, [], "dedupe") == batch


def test_valid_ranking_is_a_permutation_of_the_batch():
    assert is_valid_ranking([3, 1, 2], 3)
    assert not is_valid_ranking([1, 1, 2], 3)
    assert not is_valid_ranking([1, 2], 3)


@pytest.mark.parametrize("config", [PAIRS, TOP1])
def test_consistently_preferred_action_is_chosen(config):
    actions = [0, 1, 0, 1, 0, 1]
    batches = [[0, 1, 2, 3], [2, 3, 4, 5]]
    rankings = [[2, 4, 1, 3], [2, 4, 1, 3]]
    decision = decide_by_expected_utility(actions, batches, rankings, 2, config)
    assert decision.action == 1
    assert decision.utilities[1] > decision.utilities[0]


def test_softmax_within_actions_sums_to_one_per_action():
    utilities = np.array([1.0, 2.0, 3.0, 4.0])
    actions = np.array([0, 0, 1, 1])
    config = AggregationConfig(alpha=1, softmax="action", temperature=0.1)
    normalized = normalize(utilities, actions, config)
    assert normalized[:2].sum() == pytest.approx(1)
    assert normalized[2:].sum() == pytest.approx(1)


def test_action_without_samples_is_never_chosen():
    utilities = expected_utilities(np.array([0.2, 0.4]), np.array([0, 2]), n_actions=3)
    assert utilities[1] == -math.inf
    assert int(np.argmax(utilities)) == 2


def test_weights_reweigh_the_samples_of_an_action():
    utilities = np.array([0.9, 0.1, 0.2, 0.8])
    actions = np.array([0, 0, 1, 1])
    assert expected_utilities(utilities, actions, 2, [1, 0, 0, 1]) == pytest.approx([0.9, 0.8])
    assert expected_utilities(utilities, actions, 2, [0, 0, 1, 1]) == [-math.inf, 0.5]


@pytest.mark.parametrize("config", [PAIRS, TOP1])
def test_equal_weights_decide_as_no_weights(config):
    actions = [0, 1, 0, 1, 0, 1]
    batches = [[0, 1, 2, 3], [2, 3, 4, 5]]
    rankings = [[2, 4, 1, 3], [2, 4, 1, 3]]
    plain = decide_by_expected_utility(actions, batches, rankings, 2, config)
    weighed = decide_by_expected_utility(actions, batches, rankings, 2, config, [0.25] * 6)
    assert weighed.action == plain.action
    assert weighed.utilities == pytest.approx(plain.utilities)
