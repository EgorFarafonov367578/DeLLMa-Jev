"""Every prompt of the reproduction runs made with the original code is rendered again here.

Needs the gitignored folders results_qwen/ and results_mistral/; skipped without them.
"""

import json

import numpy as np
import pytest

from dellma.domain import Domain
from dellma.methods.dellma import DeLLMa
from dellma.prompting import PromptBuilder

from .conftest import PROJECT_ROOT, compose, load_forecast

pytestmark = pytest.mark.legacy

LEGACY_RUNS = {"results_qwen": "qwen3.7-flash", "results_mistral": "mistral-small-3.2"}
PAIRS_DIR = "dellma/rank-minibatch/sample_size=64_minibatch_size=32_overlap_pct=25"


@pytest.fixture(scope="module", params=list(LEGACY_RUNS))
def legacy(request, workspace):
    root = PROJECT_ROOT / request.param / "agriculture" / "2021"
    if not root.exists():
        pytest.skip(f"{root} is not available")
    config = compose(workspace, llm=LEGACY_RUNS[request.param], method="dellma")
    forecast = load_forecast(workspace, config)
    domain = Domain(config.domain)
    return root, config, domain, PromptBuilder(domain, forecast.context, forecast.beliefs), forecast


def test_zero_shot(legacy):
    root, _, domain, prompts, _ = legacy
    for problem in domain.problems():
        expected = (root / "zero-shot" / problem.id / "prompt" / "prompt_0.txt").read_text()
        assert prompts.direct_decision(problem).user == expected, problem.id


def test_chain_of_thought(legacy):
    """Steps 2 and 3 embed the recorded answers of the previous steps."""
    root, _, domain, prompts, _ = legacy
    for problem in domain.problems():
        chain = json.loads((root / "cot" / problem.id / "prompt" / "prompt.json").read_text())
        factors, likelihoods = chain[0]["response"], chain[1]["response"]
        rendered = [
            prompts.cot_factors(problem),
            prompts.cot_likelihoods(problem, factors),
            prompts.cot_decision(problem, factors, likelihoods),
        ]
        assert [step.user for step in rendered] == [step["prompt"] for step in chain], problem.id


def test_dellma_pairs(legacy):
    root, config, domain, prompts, forecast = legacy
    method = DeLLMa(config.method)
    rng = np.random.RandomState(config.seed)
    for problem in domain.problems():
        plan = method.plan(problem, forecast.beliefs, rng)
        prompt_dir = root / PAIRS_DIR / problem.id / "prompt"
        assert len(plan.batches) == len(list(prompt_dir.glob("prompt_*.txt"))), problem.id
        for index, batch in enumerate(plan.batches):
            rendered = prompts.ranking(problem, [plan.samples[i] for i in batch]).user
            assert rendered == (prompt_dir / f"prompt_{index}.txt").read_text(), (problem.id, index)
