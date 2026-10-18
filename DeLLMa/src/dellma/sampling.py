"""Sampling state-action pairs for utility elicitation (paper §3.3, Algorithm 2).

The random draws happen in exactly the order of the authors' code, so a seed reproduces the
original prompts byte for byte.
"""

from typing import Annotated, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

from dellma.beliefs import BeliefDistribution, State


class StateActionSample(BaseModel):
    state: State
    action: int


class PerActionSampling(BaseModel):
    """DeLLMa-Pairs/Top1: the same sampled states for every action (variance reduction), ranked
    in overlapping minibatches."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["per_action"] = "per_action"
    samples_per_action: int = Field(64, gt=0)
    minibatch_size: int = Field(32, gt=1)
    overlap: float = Field(0.25, ge=0, lt=1)

    @model_validator(mode="after")
    def _stride_is_positive(self) -> "PerActionSampling":
        if minibatch_stride(self.minibatch_size, self.overlap) < 1:
            raise ValueError("minibatch_size x (1 - overlap) must be at least 1")
        return self


class UniformActionSampling(BaseModel):
    """DeLLMa-Naive: each sampled state gets a uniformly random action; one batch, no overlap."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["uniform_actions"] = "uniform_actions"
    total_samples: int = Field(50, gt=1)


SamplingConfig = Annotated[PerActionSampling | UniformActionSampling, Field(discriminator="kind")]


class SamplingPlan(BaseModel):
    samples: list[StateActionSample]
    batches: list[list[int]]


def plan_samples(
    config: PerActionSampling | UniformActionSampling,
    beliefs: BeliefDistribution,
    n_actions: int,
    rng: np.random.RandomState,
) -> SamplingPlan:
    match config:
        case PerActionSampling():
            samples = _same_states_for_every_action(config, beliefs, n_actions, rng)
            batches = overlapping_batches(len(samples), config.minibatch_size, config.overlap)
        case UniformActionSampling():
            samples = _uniformly_random_actions(config, beliefs, n_actions, rng)
            batches = [list(range(len(samples)))]
    return SamplingPlan(samples=samples, batches=batches)


def count_batches(config: PerActionSampling | UniformActionSampling, n_actions: int) -> int:
    match config:
        case PerActionSampling():
            n_samples = config.samples_per_action * n_actions
            return len(overlapping_batches(n_samples, config.minibatch_size, config.overlap))
        case UniformActionSampling():
            return 1


def minibatch_stride(size: int, overlap: float) -> int:
    return int(size * (1 - overlap))


def overlapping_batches(n_samples: int, size: int, overlap: float) -> list[list[int]]:
    """Consecutive windows of `size` sample ids that share `overlap` of their samples."""
    batches = []
    for start in range(0, n_samples, minibatch_stride(size, overlap)):
        end = min(n_samples, start + size)
        batches.append(list(range(start, end)))
        if end == n_samples:
            break
    return batches


def _same_states_for_every_action(
    config: PerActionSampling,
    beliefs: BeliefDistribution,
    n_actions: int,
    rng: np.random.RandomState,
) -> list[StateActionSample]:
    states = [beliefs.sample(rng) for _ in range(config.samples_per_action)]
    order = np.arange(config.samples_per_action * n_actions)
    rng.shuffle(order)
    return [
        StateActionSample(
            state=states[i % config.samples_per_action],
            action=int(i // config.samples_per_action),
        )
        for i in order
    ]


def _uniformly_random_actions(
    config: UniformActionSampling,
    beliefs: BeliefDistribution,
    n_actions: int,
    rng: np.random.RandomState,
) -> list[StateActionSample]:
    samples = []
    for _ in range(config.total_samples):
        state = beliefs.sample(rng)
        samples.append(StateActionSample(state=state, action=int(rng.choice(n_actions))))
    return samples
