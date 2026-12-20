"""The prompts must equal, byte for byte, those rendered by the authors' code.

Golden files in fixtures/golden_prompts were rendered by the original implementation (commit
5217db6) with the same artifacts: qwen3.7-flash for agriculture, GPT-4 for stocks.
"""

import json

import numpy as np
import pytest

from dellma.context import build_context_source
from dellma.domain import Domain
from dellma.forecasting import ArtifactStore
from dellma.methods.dellma import DeLLMa, DeLLMaConfig
from dellma.methods.utility import AggregationConfig
from dellma.prompting import PromptBuilder, report_summary_prompt
from dellma.sampling import PerActionSampling, UniformActionSampling

from .conftest import FIXTURES, compose, load_forecast

GOLDEN = FIXTURES / "golden_prompts"
ARTIFACTS_OF = {"agriculture-2021": "qwen3.7-flash", "stocks-2023-12": "gpt-4-1106-preview"}
COT_FACTORS = {"unknown factors": ["weather conditions", "market demand"], "notes": "synthetic"}
COT_LIKELIHOODS = {"weather conditions": {"drought": "likely", "normal": "somewhat likely"}}
SAMPLINGS = {
    "dellma": {
        "agriculture-2021": PerActionSampling(samples_per_action=64, overlap=0.25),
        "stocks-2023-12": PerActionSampling(samples_per_action=64, overlap=0.5),
    },
    "dellma-naive": UniformActionSampling(total_samples=50),
    "dellma-s8-m10-q30": PerActionSampling(samples_per_action=8, minibatch_size=10, overlap=0.3),
}


@pytest.fixture(scope="module", params=list(ARTIFACTS_OF))
def setup(request, workspace):
    config = compose(workspace, request.param, ARTIFACTS_OF[request.param])
    forecast = load_forecast(workspace, config)
    domain = Domain(config.domain)
    return domain, PromptBuilder(domain, forecast.context, forecast.beliefs), forecast.beliefs


def golden_problems(domain: Domain, method: str) -> dict:
    files = (GOLDEN / domain.config.name / method).glob("*")
    return {path.stem: path for path in files}


def test_zero_shot_prompts(setup):
    domain, prompts, _ = setup
    golden = golden_problems(domain, "zero-shot")
    checked = [p for p in domain.problems() if p.id in golden]
    assert checked
    for problem in checked:
        assert prompts.direct_decision(problem).user == golden[problem.id].read_text()


def test_chain_of_thought_prompts(setup):
    domain, prompts, _ = setup
    golden = golden_problems(domain, "cot")
    for problem in [p for p in domain.problems() if p.id in golden]:
        expected = json.loads(golden[problem.id].read_text())
        steps = [
            prompts.cot_factors(problem),
            prompts.cot_likelihoods(problem, COT_FACTORS),
            prompts.cot_decision(problem, COT_FACTORS, COT_LIKELIHOODS),
        ]
        assert [step.user for step in steps] == expected


@pytest.mark.parametrize("method", list(SAMPLINGS))
def test_seeded_ranking_prompts(setup, method):
    domain, prompts, beliefs = setup
    sampling = SAMPLINGS[method]
    if isinstance(sampling, dict):
        sampling = sampling[domain.config.name]
    dellma = DeLLMa(
        DeLLMaConfig(sampling=sampling, aggregations={"pairs": AggregationConfig(alpha=1)})
    )
    golden = golden_problems(domain, method)
    rng = np.random.RandomState(0)
    checked = 0
    for problem in domain.problems():
        plan = dellma.plan(problem, beliefs, rng)
        if problem.id in golden:
            rendered = [
                prompts.ranking(problem, [plan.samples[i] for i in batch]).user
                for batch in plan.batches
            ]
            assert rendered == json.loads(golden[problem.id].read_text()), problem.id
            checked += 1
    assert checked == len(golden)


def test_belief_elicitation_prompt(setup):
    domain, prompts, _ = setup
    expected = (GOLDEN / domain.config.name / "belief-generation.txt").read_text()
    assert prompts.belief_elicitation().user == expected


def test_report_summary_prompt(workspace):
    config = compose(workspace)
    report = workspace.resolve(config.domain.context.report).read_text()
    prompt = report_summary_prompt(Domain(config.domain), report)
    assert prompt.user == (GOLDEN / "agriculture-2021" / "report-summary.txt").read_text()
    assert prompt.system == config.domain.system_prompt


def test_a_domain_can_replace_the_agriculture_wording(workspace):
    domain = Domain(compose(workspace, "degree").domain)
    report = workspace.resolve(domain.config.context.report).read_text()
    summary_prompt = report_summary_prompt(domain, report).user
    assert "labor market report" in summary_prompt
    for agricultural in ("USDA", "farmer", "plant"):
        assert agricultural not in summary_prompt


def test_fixed_state_values_are_given_to_the_llm(workspace):
    config = compose(workspace, domain="agriculture-2021-grid")
    domain = Domain(config.domain)
    summary = ArtifactStore.of(workspace, "agriculture-2021", config.llm.name).load_summary()
    context = build_context_source(
        config.domain.context, workspace, budget=10, unit="acres", summary=summary
    )
    problem = domain.full_problem()
    fixed = domain.fixed_values(problem.products)
    prompt = PromptBuilder(domain, context).belief_elicitation(fixed).user
    # the authors' prompt, with the given values listed before the JSON instructions
    head, tail = (
        (GOLDEN / "agriculture-2021" / "belief-generation.txt")
        .read_text()
        .split("You should format your response", 1)
    )
    listed = "\n".join(f"- {variable}: {'; '.join(values)}" for variable, values in fixed.items())
    assert prompt == (
        head + "\nThe values of the following state variables are given. For each of them, use"
        " exactly these values as the keys of its JSON object, instead of enumerating your"
        f" own:\n{listed}\n\nYou should format your response" + tail
    )
    assert listed.startswith("- apple price change: decrease (more than 5%)")
