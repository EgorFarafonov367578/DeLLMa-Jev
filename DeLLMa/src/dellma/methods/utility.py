"""Rankings -> utility function (paper §3.3) -> expected-utility decision (paper §3.4)."""

import math
from collections.abc import Callable, Sequence
from itertools import combinations
from typing import Literal

import choix
import numpy as np
from pydantic import BaseModel, ConfigDict
from scipy.special import softmax

from dellma.methods.base import Decision

BRADLEY_TERRY_MAX_ITERATIONS = 10_000


class AggregationConfig(BaseModel):
    """How rankings become a decision.

    comparisons: `rank2pairs` (DeLLMa-Pairs) or `one_vs_all` (DeLLMa-Top1).
    alpha: regularization of the Bradley-Terry fit (choix ILSR).
    softmax: normalize utilities over all samples (`full`) or within each action (`action`).
    ranking_repair: how to read rankings with duplicates or missing pairs; `legacy` reproduces
        the authors' evaluator, `dedupe` keeps the first mention and appends what is missing.
    """

    model_config = ConfigDict(extra="forbid")

    comparisons: Literal["rank2pairs", "one_vs_all"] = "rank2pairs"
    alpha: float
    softmax: Literal["full", "action"] = "full"
    temperature: float = 1.0
    ranking_repair: Literal["legacy", "dedupe"] = "legacy"


def decide_by_expected_utility(
    sample_actions: Sequence[int],
    batches: Sequence[Sequence[int]],
    rankings: Sequence[Sequence[int]],
    n_actions: int,
    config: AggregationConfig,
    weights: Sequence[float] | None = None,
) -> Decision:
    """`rankings[i]` ranks the pairs of `batches[i]` by their 1-based position in the prompt.
    `weights` re-weighs the samples; by default every sample counts equally."""
    actions = np.asarray(sample_actions)
    utilities = sample_utilities(sample_actions, batches, rankings, config)
    expected = expected_utilities(utilities, actions, n_actions, weights)
    return Decision(action=int(np.argmax(expected)), utilities=tuple(expected))


def sample_utilities(
    sample_actions: Sequence[int],
    batches: Sequence[Sequence[int]],
    rankings: Sequence[Sequence[int]],
    config: AggregationConfig,
) -> np.ndarray:
    """The fitted utility of every sample, normalized as `config` says: the utility table a set
    of rankings defines."""
    orders = [
        ranked_sample_ids(batch, rank, config.ranking_repair)
        for batch, rank in zip(batches, rankings, strict=True)
    ]
    actions = np.asarray(sample_actions)
    return normalize(fit_utilities(orders, len(actions), config), actions, config)


def ranked_sample_ids(batch: Sequence[int], rank: Sequence[int], repair: str) -> list[int]:
    """Sample ids of a minibatch, from the most to the least preferred."""
    positions = _REPAIRS[repair](rank, len(batch))
    return [batch[position] for position in positions if position < len(batch)]


def is_valid_ranking(rank: Sequence[int], batch_size: int) -> bool:
    return sorted(rank) == list(range(1, batch_size + 1))


def fit_utilities(orders: Sequence[Sequence[int]], n_samples: int, config: AggregationConfig):
    """Bradley-Terry utilities of all samples from the minibatch rankings."""
    if config.comparisons == "rank2pairs":
        pairs = [pair for order in orders for pair in combinations(order, 2)]
        return choix.ilsr_pairwise(
            n_samples, pairs, alpha=config.alpha, max_iter=BRADLEY_TERRY_MAX_ITERATIONS
        )
    winners = [[order[0], list(order[1:])] for order in orders if order]
    return choix.ilsr_top1(
        n_samples, winners, alpha=config.alpha, max_iter=BRADLEY_TERRY_MAX_ITERATIONS
    )


def normalize(utilities: np.ndarray, actions: np.ndarray, config: AggregationConfig) -> np.ndarray:
    scaled = utilities / config.temperature
    if config.softmax == "full":
        return softmax(scaled)
    normalized = np.empty_like(scaled)
    for action in np.unique(actions):
        normalized[actions == action] = softmax(scaled[actions == action])
    return normalized


def expected_utilities(
    utilities: np.ndarray,
    actions: np.ndarray,
    n_actions: int,
    weights: Sequence[float] | None = None,
) -> list[float]:
    """Monte Carlo estimate per action (paper eq. 3); an action without samples, or whose samples
    all weigh nothing, never wins. With `weights`, an action's samples are averaged weighted,
    e.g. by the probability of their states under another forecast."""
    weights = np.ones(len(utilities)) if weights is None else np.asarray(weights, dtype=float)
    expected = []
    for action in range(n_actions):
        selected = actions == action
        total = weights[selected].sum()  # 0.0 when the action has no samples
        expected.append(
            float((utilities[selected] * weights[selected]).sum() / total)
            if total > 0
            else -math.inf
        )
    return expected


def _legacy_positions(rank: Sequence[int], batch_size: int) -> list[int]:
    """The authors' repair, kept verbatim for comparability with their numbers: it pads only up
    to len(rank), keeps duplicates, and lets position 0 wrap around to the last pair."""
    positions = [int(r) - 1 for r in rank]
    if set(positions) != set(range(len(positions))):
        positions = positions + list(set(range(len(positions))) - set(positions))
    return positions


def _deduplicated_positions(rank: Sequence[int], batch_size: int) -> list[int]:
    mentioned = dict.fromkeys(r - 1 for r in rank if 1 <= r <= batch_size)
    return [*mentioned, *(position for position in range(batch_size) if position not in mentioned)]


_REPAIRS: dict[str, Callable[[Sequence[int], int], list[int]]] = {
    "legacy": _legacy_positions,
    "dedupe": _deduplicated_positions,
}
