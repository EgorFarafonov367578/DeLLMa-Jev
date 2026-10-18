import os
import json
import argparse
from typing import Dict
from tqdm import tqdm
from utils.prompt_utils import (
    inference,
    majority_voting_inference,
    chain_of_thought_inference,
)

from agent.farmagent import FarmAgent
from agent.tradeagent import TradeAgent
from agent.agent import StateConfig, ActionConfig, PreferenceConfig
from utils.data_utils import get_combinations, FRUITS, STOCKS
from functools import partial
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np


def parse_baseline_response(response: Dict[str, str]) -> int:
    try:
        decision = int(response["decision"].split(".")[0].split()[1]) - 1
    except ValueError:
        decision = -1
    return decision


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--agent_name", type=str, default="farmer", choices=["farmer", "trader"]
    )
    parser.add_argument("--year", type=str, default="2021")
    parser.add_argument(
        "--sample_size", type=int, default=16, help="number of beliefs to sample"
    )
    parser.add_argument(
        "--minibatch_size",
        type=int,
        default=32,
        help="minibatch size for DeLLMa prompt",
    )
    parser.add_argument(
        "--overlap_pct",
        type=float,
        default=0.25,
        help="overlap percentage for DeLLMa prompt",
    )
    parser.add_argument(
        "--sc-samples",
        type=int,
        default=5,
        help="number of samples for self-consistency",
    )
    parser.add_argument(
        "--results_path", type=str, default="results", help="path to data folder"
    )
    parser.add_argument(
        "--workers", type=int, default=8, help="number of parallel API requests"
    )
    parser.add_argument(
        "--max_instances",
        type=int,
        default=None,
        help="only run the first N decision problems (for trial runs)",
    )
    parser.add_argument("--seed", type=int, default=0, help="seed for state sampling")

    # Method
    parser.add_argument(
        "--dellma_mode",
        type=str,
        default="zero-shot",
        choices=["zero-shot", "self-consistency", "cot", "rank", "rank-minibatch"],
    )

    args = parser.parse_args()
    if args.agent_name == "farmer":
        products = FRUITS[args.year]
        domain = "agriculture"
        agent_init_fct = partial(
            FarmAgent,
            raw_context_fname=f"fruit-sept-{args.year}.txt",
        )
        budget = 10
    else:
        products = STOCKS
        domain = "stocks"
        agent_init_fct = partial(
            TradeAgent,
            history_length=24,
        )
        budget = 10000
        args.year = ""

    action_config = ActionConfig(budget=budget)

    if args.dellma_mode.startswith("rank"):
        result_folder = (
            f"{args.results_path}/{domain}/{args.year}/dellma/{args.dellma_mode}"
        )
        if args.dellma_mode == "rank-minibatch":
            result_folder = f"{result_folder}/sample_size={args.sample_size}_minibatch_size={args.minibatch_size}_overlap_pct={int(args.overlap_pct*100)}"
        state_enum_mode = "sequential"
        preference_config = PreferenceConfig(
            pref_enum_mode=args.dellma_mode,
            sample_size=args.sample_size,
            # if dellma_mode is rank, then all below are ignored
            minibatch_size=args.minibatch_size,
            overlap_pct=args.overlap_pct,
        )
    elif args.dellma_mode in ["zero-shot", "self-consistency", "cot"]:
        result_folder = f"{args.results_path}/{domain}/{args.year}/{args.dellma_mode}"
        state_enum_mode = "base"
        preference_config = PreferenceConfig()
    else:
        raise ValueError(f"Unknown dellma mode: {args.dellma_mode}")

    if not os.path.exists(result_folder):
        os.makedirs(result_folder)
    np.random.seed(args.seed)
    combs = get_combinations(args.agent_name, source_year=args.year)
    if args.max_instances is not None:
        combs = combs[: args.max_instances]

    # prompts are prepared sequentially (state sampling uses the global numpy RNG);
    # only the API calls are run in parallel
    jobs = []
    for choices in tqdm(combs, desc="Preparing prompts"):
        agent = agent_init_fct(
            choices=choices,
            state_config=StateConfig(state_enum_mode),
            action_config=action_config,
            preference_config=preference_config,
        )
        if args.dellma_mode == "cot":
            prompts = agent.prepare_chain_of_thought_prompt()
        else:
            prompts = agent.prepare_dellma_prompt()
        if type(prompts) == str:
            prompts = [prompts]
        if args.dellma_mode == "cot":
            inference_fct = partial(
                chain_of_thought_inference,
                system_content=agent.system_content,
            )
        elif args.dellma_mode == "self-consistency":
            inference_fct = partial(
                majority_voting_inference,
                system_content=agent.system_content,
                num_samples=args.sc_samples,
            )
        else:
            inference_fct = partial(
                inference,
                system_content=agent.system_content,
            )

        path = f"{result_folder}/{'-'.join(choices)}"
        if not os.path.exists(path):
            os.makedirs(path)
        if not os.path.exists(path + "/prompt"):
            os.makedirs(path + "/prompt")
        if not os.path.exists(path + "/response"):
            os.makedirs(path + "/response")

        if args.dellma_mode == "cot":
            # the chain is a single job: later prompts depend on earlier responses
            jobs.append((inference_fct, path, None, prompts))
        else:
            for i, prompt in enumerate(prompts):
                # resume: keep prompt/response pairs that were already produced
                if os.path.exists(f"{path}/response/response_{i}.json"):
                    continue
                # save dellma prompt
                with open(f"{path}/prompt/prompt_{i}.txt", "w") as f:
                    f.write(prompt)
                jobs.append((inference_fct, path, i, prompt))

    def run_job(job):
        inference_fct, path, i, prompt = job
        if i is None:
            if os.path.exists(f"{path}/response/response_0.json"):
                return
            output = inference_fct(chain=prompt)
            with open(f"{path}/prompt/prompt.json", "w") as f:
                json.dump(output["query"], f, indent=4)
            # evaluate_dellma.py reads response_0.json for every baseline
            with open(f"{path}/response/response_0.json", "w") as f:
                json.dump(output["response"], f, indent=4)
        else:
            response = inference_fct(prompt)
            # save dellma response
            with open(f"{path}/response/response_{i}.json", "w") as f:
                json.dump(response, f, indent=4)

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(run_job, job) for job in jobs]
        failed = 0
        for future in tqdm(as_completed(futures), total=len(futures), desc="Querying LLM"):
            try:
                future.result()
            except Exception as e:
                failed += 1
                print(f"job failed: {e}")
    if failed:
        print(f"{failed}/{len(jobs)} jobs failed; rerun the same command to resume")
