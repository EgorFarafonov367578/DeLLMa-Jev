"""Renders prompts with the ORIGINAL agent code (commit 5217db6) -> fixtures/golden_prompts.

Must run inside an export of that commit, whose modules (agent/, utils/) and caches (cache/,
data/agriculture/reports/summary/) it imports; see fixtures/README.md. Agriculture uses the
qwen3.7-flash summary and forecast (no LLM_CACHE_TAG), stocks the GPT-4 forecast of the authors.

    python render_golden_prompts.py OUT_DIR
"""

import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.getcwd())
from agent.agent import ActionConfig, PreferenceConfig, StateConfig
from agent.farmagent import FarmAgent
from agent.tradeagent import TradeAgent
from utils.data_utils import FRUITS, STOCKS, get_combinations

DOMAINS = {
    "agriculture-2021": dict(
        agent="farmer",
        products=FRUITS["2021"],
        budget=10,
        factory=lambda **kw: FarmAgent(raw_context_fname="fruit-sept-2021.txt", **kw),
    ),
    "stocks-2023-12": dict(
        agent="trader",
        products=STOCKS,
        budget=10000,
        factory=lambda **kw: TradeAgent(history_length=24, **kw),
    ),
}
# Answers fed into chain-of-thought steps 2 and 3 (any JSON works; these are made up).
COT_FACTORS = {"unknown factors": ["weather conditions", "market demand"], "notes": "synthetic"}
COT_LIKELIHOODS = {"weather conditions": {"drought": "likely", "normal": "somewhat likely"}}
# Which problems (index in the canonical enumeration) are kept. Seeded DeLLMa prompts of large
# problems take megabytes, so only small ones are stored; the RNG still runs over all problems.
DIRECT_PROBLEMS = (0, -1)
SEEDED_PROBLEMS = (0, 1, 57)
SEEDED_PROBLEMS_STOCK_PAIRS = (0, 1)


def save(out: Path, path: str, text: str) -> None:
    target = out / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)


def agent_for(domain, choices, state_mode, preference):
    spec = DOMAINS[domain]
    return spec["factory"](
        choices=list(choices),
        state_config=StateConfig(state_mode),
        action_config=ActionConfig(budget=spec["budget"]),
        preference_config=preference,
    )


def problem_id(choices) -> str:
    return "-".join(sorted(choices)).lower()


def render_direct(out, domain, problems):
    for choices in problems:
        agent = agent_for(domain, choices, "base", PreferenceConfig())
        save(out, f"{domain}/zero-shot/{problem_id(choices)}.txt", agent.prepare_dellma_prompt())
        first, second, third = agent.prepare_chain_of_thought_prompt()
        chain = [first, second(COT_FACTORS), third(COT_FACTORS, COT_LIKELIHOODS)]
        save(out, f"{domain}/cot/{problem_id(choices)}.json", json.dumps(chain, indent=1))


def render_seeded(out, domain, method, preference, keep):
    """Same order of random draws as the original main.py: one seed, problems in sequence."""
    np.random.seed(0)
    for choices in get_combinations(DOMAINS[domain]["agent"], source_year="2021"):
        agent = agent_for(domain, choices, "sequential", preference)
        prompts = agent.prepare_dellma_prompt()
        if problem_id(choices) in keep:
            save(
                out, f"{domain}/{method}/{problem_id(choices)}.json", json.dumps(prompts, indent=1)
            )


def render_forecasting(out, domain):
    spec = DOMAINS[domain]
    agent = agent_for(domain, spec["products"], "sequential", PreferenceConfig())
    save(out, f"{domain}/belief-generation.txt", agent.prepare_belief_dist_generation_prompt())
    if domain == "agriculture-2021":
        report = Path(agent.raw_context_fname).read_text()
        save(out, f"{domain}/report-summary.txt", agent._format_summary_prompt(report))


def ids(combos, indices) -> set[str]:
    return {problem_id(combos[index]) for index in indices}


def main(out: Path) -> None:
    for domain, spec in DOMAINS.items():
        combos = get_combinations(spec["agent"], source_year="2021")
        render_direct(out, domain, [combos[index] for index in DIRECT_PROBLEMS])
        render_forecasting(out, domain)
        stocks = domain == "stocks-2023-12"
        pairs = PreferenceConfig(
            "rank-minibatch", sample_size=64, minibatch_size=32, overlap_pct=0.5 if stocks else 0.25
        )
        keep_pairs = SEEDED_PROBLEMS_STOCK_PAIRS if stocks else SEEDED_PROBLEMS
        render_seeded(out, domain, "dellma", pairs, ids(combos, keep_pairs))
        naive = PreferenceConfig("rank", sample_size=50, minibatch_size=32, overlap_pct=0.25)
        render_seeded(out, domain, "dellma-naive", naive, ids(combos, SEEDED_PROBLEMS))
        uneven = PreferenceConfig(
            "rank-minibatch", sample_size=8, minibatch_size=10, overlap_pct=0.3
        )
        render_seeded(out, domain, "dellma-s8-m10-q30", uneven, ids(combos, SEEDED_PROBLEMS))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
