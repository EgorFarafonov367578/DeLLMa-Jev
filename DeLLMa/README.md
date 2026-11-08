# DeLLMa: Decision Making Under Uncertainty with Large Language Models

Reimplementation of [DeLLMa](https://dellma.github.io) (Liu, Fu, Yogatama, Neiswanger, ICLR 2025)
on top of the authors' [code](https://github.com/DeLLMa/DeLLMa). One agent, configured by YAML,
for every domain; typed LLM answers via structured output; one command per experiment.

The prompts are the authors' prompts, byte for byte, and the evaluator reproduces the authors'
numbers on their recorded runs — both are checked by tests (see [Tests](#tests)).

## Method

| Paper | Code |
|---|---|
| Decision problem P = (G, A, C) | `problem.DecisionProblem`, built by `domain.Domain` from `configs/domains/*.yaml` |
| §3.1 State enumeration | `state_variables` in the domain config |
| §3.2 State forecasting, Alg. 1 | `forecasting.Forecaster` (once per domain and LLM, stored in `artifacts/`), `beliefs.BeliefDistribution` |
| §3.3 Utility elicitation, Alg. 2 | `sampling` (variance reduction, overlapping minibatches), `methods.dellma.DeLLMa`, `methods.utility` (Rank2Pairs / One-vs-All, Bradley–Terry) |
| §3.4 Expected utility maximization | `methods.utility.decide_by_expected_utility` |
| Baselines (§4) | `methods.direct` (zero-shot, self-consistency), `methods.chain_of_thought` |
| Metrics (§4, App. B) | `evaluation`: accuracy and normalized utility by number of actions |

Every method has three phases: `plan` (sampling, no LLM, seeded), `elicit` (LLM calls) and
`decide` (pure math). DeLLMa-Pairs and DeLLMa-Top1 are two `aggregations` of the same
elicitation, so one run scores both.

## Quick start

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
echo "LLM_API_KEY=..." > .env          # an OpenAI-compatible API key (routerai by default)

dellma run -d agriculture-2021 -l qwen3.7-flash -m zero-shot -m cot -m dellma
dellma report runs/agriculture-2021 --markdown
```

`run` generates the missing forecasting artifacts, asks the LLM, stores everything in
`runs/<domain>/<llm>/<method>/` and prints the results. Running it again resumes: finished
problems and logged calls are not asked again.

| Command | What it does |
|---|---|
| `dellma run -d D -l L -m M [-m M2 ...]` | run (or resume) methods; `--dry-run` prints how many LLM calls are needed |
| `dellma run ... --sizes 2,3` / `--limit 56` | only some problems; samples stay the same as in the full run, so runs can be extended |
| `dellma run ... --artifacts-from gpt-4-1106-preview` | use another LLM's report summary and state forecast |
| `dellma run ... -j jev-1.13` | the Jev model for the methods that ask Jev (preset in `configs/jevs/`) |
| `dellma evaluate RUN` | score again from the saved answers and the run's own config, without LLM calls |
| `dellma report RUN_OR_FOLDER ... [--markdown]` | results table (from saved metrics when up to date) |
| `dellma forecast -d D -l L` | steps 1–2 only: report summary and state forecast |
| `dellma import-legacy results_qwen -d agriculture-2021 -l qwen3.7-flash` | import result folders of the original code |

## Configuration

An experiment is a domain, an LLM, a method and, for methods that ask Jev, a Jev — presets in
`configs/` — plus a seed:

- `configs/domains/` — products, budget, prompts' goal and system message, state variables,
  context source (`usda_report` | `price_history`) and ground truth
  (`next_season_revenue` | `holding_return`). A new domain is a new YAML file; a new kind of data
  is a small class in `context.py` / `ground_truth.py`. The report prompts' domain phrases
  (`context.wording`) and `decision_topic` default to the authors' agriculture texts;
  `configs/domains/degree.yaml` is a small test domain that sets its own.
- `configs/llms/` — model id, provider pinning, reasoning, `structured_output`
  (`json_schema`, or `json_object` for providers without JSON-schema support).
- `configs/methods/` — `zero-shot`, `self-consistency`, `cot`, `dellma` (Pairs + Top1),
  `dellma-naive`, and the authors' Stocks settings `dellma-stocks`, `dellma-naive-stocks`.
  A DeLLMa preset is laid out by the paper's steps, and steps 2 and 3 each say who does them:
  ```yaml
  forecasting: {kind: llm}                # step 2: probabilities of the state values
  utility: {kind: llm, temperature: 0.0}  # step 3: who orders the pairs of each minibatch
  ```
  `kind: jev` hands a step to Jev (TypeSafe AI via routerai's decisions API, `jev.py`, the
  `typesafe-sdk` package, the same `LLM_API_KEY`). Which Jev is chosen with `-j`, like the LLM
  with `-l`: `configs/jevs/` has `jev-1.13` and `jev-1.14` (`name`, `model`); any routerai
  decisions model works, e.g. `cloudflare/clef`. Runs that ask Jev live in
  `runs/<domain>/<llm>/<jev>/<method>/`, so runs of different Jev models never mix:
  - `dellma-jev-forecasting`: the LLM still enumerates the values; Jev answers one `choice`
    question per variable. Stored as `artifacts/<domain>/<llm>/state_beliefs.<jev>.json` and
    shown as numbers in the ranking prompts.
  - `dellma-jev-utility`: Jev scores every pair of a minibatch on a `very bad … very good` rubric
    (one request per minibatch, the problem statement as its `state`); the pairs are ordered by
    score and aggregated into Pairs / Top1 as usual.
  - `dellma-jev-full`: both steps by Jev; the LLM only enumerates the state values (and writes the
    report summary).

  `jev-zero-shot` is zero-shot with Jev instead of the LLM: Jev gets the problem (context, goal,
  actions) and one `choice` question over the action labels; the most probable action is chosen,
  and the probabilities are the decision's utilities (ties show in the report). The LLM of `-l` is
  only used for its report summary in the context.

  `cot-jev` is chain of thought with Jev deciding: the LLM reasons through the first two `cot`
  steps (the unknown factors, then the likelihoods of their values) but does not decide; Jev gets
  the problem plus that reasoning and the `jev-zero-shot` question. Left to the authors' prompts,
  deepseek already named an action in the first step in 115 of 120 Stocks problems, and Jev
  copied it; so both steps add "do not make a decision yet", and the factors come in a strict
  schema (`UnknownFactorsAnswer`: factor + description) with no room for a decision.

  Jev calls are logged in `transcript.jsonl` and replayed from it by call id, like LLM calls.
  Their cost is 0 in reports: `typesafe-sdk` returns only their tokens.

  Other settings (sample sizes, overlap, Bradley–Terry alpha) are another preset file; the run
  directory is named after the preset.

The resolved config is saved as `runs/.../config.yaml`; a run directory refuses to resume with a
different config.

## Structured output

Answers are Pydantic models (`answers.py`). `llm.LLM.ask(call_id, prompt, AnswerType)` sends the
type to `client.chat.completions.parse()`, which turns it into a strict JSON schema, and returns an
instance of the type. The decision field is a `Literal` of the action labels, so the model cannot
name an action that does not exist. Answers whose keys the model chooses (the state forecast, the
first CoT steps) are asked in JSON mode, with the authors' `<json>` suffix on the user message (some
providers refuse JSON mode otherwise), and validated locally. Invalid answers are asked again;
transport errors are retried by the SDK. routerai returns upstream errors in the body of a 200
response: they are reported with the provider's message, and overloads (codes 429, 503) are waited
out for about two minutes before the problem is left unfinished.

## Run directory

```
runs/<domain>/<llm>/[<jev>/]<run>/
  config.yaml          resolved experiment config
  problems/<id>.json   samples, minibatches and LLM answers of each finished problem
  transcript.jsonl     every LLM and Jev call: request, answer, tokens, cost (also the resume cache)
  metrics.json         latest evaluation
artifacts/<domain>/<llm>/report_summary.json, state_beliefs.json
```

## Differences from the original code

- Structured output instead of JSON mode with a `<json>` suffix; answers are no longer lower-cased
  (existing artifacts were, so prompts built from them are unchanged).
- Self-consistency uses temperature 0.5 as in the paper (the code used 0.7). Majority-vote ties go
  to the answer given first, not to an arbitrary one.
- A problem whose LLM calls keep failing is left unfinished and retried by the next `run`, instead
  of being scored with an empty ranking. Imported legacy runs keep the old behaviour.
- Sample ids are stored, not re-parsed from prompts; this fixes the original evaluator for
  overlaps where `int(m·(1−q)) ≠ m − int(m·q)`. An action without samples is never chosen (the
  original returned a wrong index in that case).
- Rankings with duplicates or missing pairs are read as the authors did
  (`ranking_repair: legacy`); `dedupe` is an alternative. Reports show how many rankings were
  invalid.
- Reports count *ties*: decisions where another action has the same utility. With the authors'
  Stocks settings (`softmax: action`) every action's expected utility is 1 / samples per action,
  so almost every Stocks decision is a tie decided by floating-point noise (and the first action,
  AMD, was the best stock in every problem it appears in). The `*-stocks` presets reproduce that
  scoring only for comparability.

## Tests

```bash
.venv/bin/pytest -m "not legacy"   # fast suite
.venv/bin/pytest -m legacy         # regression against the gitignored results*/ folders (~3 min)
```

- `test_prompts.py` — prompts equal golden files rendered by the original code (agriculture and
  stocks; zero-shot, CoT, Pairs, Naive, uneven overlaps, forecasting prompts).
- `test_legacy_prompts.py` — every prompt of the `results_qwen` and `results_mistral` runs.
- `test_legacy_metrics.py` — imported legacy runs (qwen, mistral, all authors' runs) get the same
  utilities as the original `evaluate_dellma.py` and the same decision on every problem that is
  not a tie.
