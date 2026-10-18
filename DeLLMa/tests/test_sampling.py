from collections import Counter

import numpy as np
import pytest
from pydantic import ValidationError

from dellma.beliefs import BeliefDistribution, Marginal, StateBeliefs
from dellma.sampling import (
    PerActionSampling,
    UniformActionSampling,
    count_batches,
    overlapping_batches,
    plan_samples,
)

BELIEFS = StateBeliefs(
    {
        "climate": {"drought": "very likely", "rain": "likely", "snow": "very unlikely"},
        "apple price": {"up": "somewhat likely", "down": "somewhat unlikely", "flat": "unlikely"},
        "pear price": {"up": "likely", "down": "likely", "flat": "likely"},
    }
)


def test_verbal_beliefs_become_normalized_scores():
    marginal = Marginal.from_beliefs(
        {"drought": "very likely", "rain": "likely", "snow": "unlikely"}
    )
    assert marginal.values == ("drought", "rain", "snow")
    assert marginal.probabilities == pytest.approx((6 / 13, 5 / 13, 2 / 13))


def test_distribution_keeps_forecast_order_and_only_asked_variables():
    distribution = BeliefDistribution.from_beliefs(BELIEFS, ["apple price", "climate"])
    state = distribution.sample(np.random.RandomState(0))
    assert list(state) == ["climate", "apple price"]


def test_sampling_is_reproducible():
    distribution = BeliefDistribution.from_beliefs(BELIEFS, list(BELIEFS.root))
    first = [distribution.sample(np.random.RandomState(7)) for _ in range(3)]
    second = [distribution.sample(np.random.RandomState(7)) for _ in range(3)]
    assert first == second


@pytest.mark.parametrize(
    ("overlap", "expected"),
    [
        (0.0, [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9]]),
        (0.5, [[0, 1, 2, 3], [2, 3, 4, 5], [4, 5, 6, 7], [6, 7, 8, 9]]),
    ],
)
def test_overlapping_batches(overlap, expected):
    assert overlapping_batches(10, 4, overlap) == expected


def test_every_action_gets_the_same_sampled_states():
    distribution = BeliefDistribution.from_beliefs(BELIEFS, list(BELIEFS.root))
    sampling = PerActionSampling(samples_per_action=16, minibatch_size=8, overlap=0.25)
    plan = plan_samples(sampling, distribution, n_actions=3, rng=np.random.RandomState(0))
    assert len(plan.samples) == 48
    assert Counter(sample.action for sample in plan.samples) == {0: 16, 1: 16, 2: 16}
    states_per_action = [
        Counter(tuple(s.state.values()) for s in plan.samples if s.action == action)
        for action in range(3)
    ]
    assert states_per_action[0] == states_per_action[1] == states_per_action[2]
    assert sorted({i for batch in plan.batches for i in batch}) == list(range(48))
    assert len(plan.batches) == count_batches(sampling, 3)


def test_naive_sampling_is_one_batch_of_random_actions():
    distribution = BeliefDistribution.from_beliefs(BELIEFS, list(BELIEFS.root))
    sampling = UniformActionSampling(total_samples=50)
    plan = plan_samples(sampling, distribution, n_actions=2, rng=np.random.RandomState(0))
    assert plan.batches == [list(range(50))]
    assert {sample.action for sample in plan.samples} == {0, 1}
    assert count_batches(sampling, 2) == 1


@pytest.mark.parametrize("bad", [{"overlap": 1.0}, {"minibatch_size": 2, "overlap": 0.75}])
def test_minibatches_must_advance(bad):
    with pytest.raises(ValidationError):
        PerActionSampling(**bad)
