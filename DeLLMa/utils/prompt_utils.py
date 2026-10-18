import os
import json
from typing import List, Dict, Callable
from time import sleep
import pandas as pd

import threading
import time

import openai
from openai import OpenAI

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# load KEY=VALUE pairs from .env (not committed) without overriding the environment
_env_fname = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(_env_fname):
    for _line in open(_env_fname):
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())

MODEL = os.environ.get("LLM_MODEL", "qwen/qwen3.7-flash")
MAX_RETRIES = 8
# thinking is disabled to keep the setup close to gpt-4-1106-preview;
# LLM_PROVIDER pins the upstream provider (routerai bills some providers far above the listed price)
EXTRA_BODY = {"reasoning": {"enabled": False}}
if os.environ.get("LLM_PROVIDER"):
    EXTRA_BODY["provider"] = {"order": [os.environ["LLM_PROVIDER"]], "allow_fallbacks": False}
MAX_PARSE_ATTEMPTS = 3
USAGE_LOG = os.path.join(PROJECT_ROOT, "usage.jsonl")
_USAGE_LOCK = threading.Lock()
_CLIENT = None


def get_client() -> OpenAI:
    # created lazily so that evaluation scripts can import this module without an API key
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = OpenAI(
            base_url=os.environ.get("LLM_BASE_URL", "https://routerai.ru/api/v1"),
            api_key=os.environ["LLM_API_KEY"],
        )
    return _CLIENT


def log_usage(response, elapsed: float):
    usage = response.usage.model_dump() if response.usage is not None else {}
    record = {"model": MODEL, "time": time.time(), "elapsed": elapsed, **usage}
    with _USAGE_LOCK:
        with open(USAGE_LOG, "a") as f:
            f.write(json.dumps(record) + "\n")

SUMMARY_PROMPT = (
    "You are a helpful agricultural expert studying a report published by the USDA"
)
ANALYST_PROMPT = "You are a helpful agricultural expert helping farmers decide what produce to plant next year."


def format_query(
    query: str,
    format_instruction: str = "You should format your response as a JSON object.",
):
    return f"{query}\n{format_instruction}"


def inference(
    query: str,
    system_content: str = ANALYST_PROMPT,
    temperature: float = 0.0,
):
    response = ""
    for parse_attempt in range(MAX_PARSE_ATTEMPTS):
        for attempt in range(MAX_RETRIES):
            try:
                start = time.time()
                completion = get_client().chat.completions.create(
                    model=MODEL,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": system_content},
                        {"role": "user", "content": query + "<json>"},
                    ],
                    temperature=temperature,
                    # gpt-4-1106-preview could not emit more than 4096 tokens; the cap also stops
                    # runaway whitespace generations that qwen sometimes produces in JSON mode
                    max_tokens=4096,
                    extra_body=EXTRA_BODY,
                    timeout=300,
                )
                log_usage(completion, time.time() - start)
                break
            except Exception as e:
                print(f"attempt {attempt + 1}/{MAX_RETRIES} failed: {e}")
                sleep(10 * (attempt + 1))
        else:
            # fail loudly instead of returning "", so that no empty response is saved
            # and an interrupted run can be resumed
            raise RuntimeError(f"LLM request failed {MAX_RETRIES} times")

        try:
            response = completion.choices[0].message.content or ""
        except Exception as e:
            print(e)
            response = ""

        try:
            return json.loads(response.lower())
        except:
            # unlike gpt-4, qwen occasionally returns truncated / malformed JSON: ask again
            print(f"unparseable response ({len(response)} chars), parse attempt {parse_attempt + 1}/{MAX_PARSE_ATTEMPTS}")

    return response


def majority_voting_inference(
    query: str | List[str | Callable],
    system_content: str = ANALYST_PROMPT,
    temperature: float = 0.7,
    num_samples: int = 5,
    use_chain_of_thought: bool = False,
):
    responses = []
    for _ in range(num_samples):
        if use_chain_of_thought:
            response = chain_of_thought_inference(
                chain=query, system_content=system_content, temperature=temperature
            )["response"]
        else:
            response = inference(query, system_content, temperature)
        responses.append(response)

    decisions = [r["decision"] for r in responses]
    majority_decision = max(set(decisions), key=decisions.count)
    response = {
        "decision": majority_decision,
        "explanation": responses,
    }
    return response


def chain_of_thought_inference(
    chain: List[str | Callable],
    system_content: str = ANALYST_PROMPT,
    temperature: float = 0.5,
):
    history = {}
    for query in chain:
        if isinstance(query, str):
            response = inference(query, system_content, temperature)
        else:
            previous_results = [history[k] for k in history.keys()]
            query = query(*previous_results)
            response = inference(query, system_content, temperature)
        history[query] = response

    return {
        "query": [{"prompt": q, "response": r} for q, r in history.items()],
        "response": response,
    }


def summarize(
    fname: str, products: List[str], temperature: float = 0.0
) -> Dict[str, str]:
    products = sorted(p.lower() for p in products)
    summary_fname = fname.split(".")[0] + "-" + "-".join(products) + ".json"
    if os.path.exists(summary_fname):
        # print(f"Summary file {summary_fname} already exists.")
        return json.load(open(summary_fname))

    report = open(fname).read()
    query = f"Below is an agriculture report published by the USDA:\n\n{report}\n\n"

    format_instruction = f"""Please write a detailed summary of the report.

You should format your response as a JSON object. The JSON object should contain the following keys:
    overview: a string that describes, in detail, the overview of the report. Your summary should focus on factors that affect the overall furuit and nut market.
    """
    for p in products:
        format_instruction += f"""
    {p}: a string that describes, in detail, information pertaining to {p} in the report. You should include information on {p} prices and production, as well as factors that affect them. 
        """
    query = format_query(query, format_instruction)
    response = inference(query, SUMMARY_PROMPT, temperature)
    try:
        response = json.loads(response.lower())
    except:
        response = response
    with open(summary_fname, "w") as f:
        json.dump(response, f, indent=4)
    return response
