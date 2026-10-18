"""Generate the cached state belief distribution (DeLLMa steps 1-2) with the current LLM.

The repository ships GPT-4 beliefs in cache/; this script overwrites them so that the whole
DeLLMa pipeline runs on the same model. Only the farmer agent is supported for now.
"""

import argparse

from agent.farmagent import FarmAgent
from agent.agent import StateConfig, ActionConfig, PreferenceConfig
from utils.data_utils import FRUITS
from utils.prompt_utils import inference


def validate(beliefs, agent: FarmAgent) -> list:
    errors = []
    if not isinstance(beliefs, dict):
        return [f"response is not a JSON object: {beliefs!r}"]
    for state in agent.state_config.states:
        if state not in beliefs:
            errors.append(f"missing state {state!r}")
            continue
        val2belief = beliefs[state]
        if not isinstance(val2belief, dict) or len(val2belief) != agent.state_config.topk:
            errors.append(f"{state!r} must map to {agent.state_config.topk} values")
            continue
        for value, belief in val2belief.items():
            if belief not in agent.belief2score:
                errors.append(f"{state!r}: unknown belief {belief!r}")
            # evaluate_dellma.py parses "state: value" pairs back out of the prompt
            if ":" in value or "," in value or ";" in value:
                errors.append(f"{state!r}: value {value!r} contains a separator")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=str, default="2021")
    parser.add_argument("--max_attempts", type=int, default=5)
    args = parser.parse_args()

    agent = FarmAgent(
        choices=FRUITS[args.year],
        raw_context_fname=f"fruit-sept-{args.year}.txt",
        state_config=StateConfig("sequential"),
        action_config=ActionConfig(),
        preference_config=PreferenceConfig(),
    )
    prompt = agent.prepare_belief_dist_generation_prompt()

    for attempt in range(args.max_attempts):
        # temperature 0 for the first try, then a little noise to escape a malformed answer
        beliefs = inference(
            prompt,
            system_content=agent.system_content,
            temperature=0.0 if attempt == 0 else 0.3,
        )
        errors = validate(beliefs, agent)
        if not errors:
            break
        print(f"attempt {attempt + 1} rejected:", *errors, sep="\n  ")
    else:
        raise RuntimeError("could not obtain a valid belief distribution")

    beliefs = {state: beliefs[state] for state in agent.state_config.states}
    agent.cache_state_beliefs(beliefs)
    print(f"saved beliefs for {len(beliefs)} state variables")
