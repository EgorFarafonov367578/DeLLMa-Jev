# DeLLMa: Decision Making Under Uncertainty with Large Language Models

Reimplementation of [DeLLMa](https://dellma.github.io) (Liu, Fu, Yogatama, Neiswanger, ICLR 2025)
on top of the authors' [code](https://github.com/DeLLMa/DeLLMa). One agent, configured by YAML,
for every domain; typed LLM answers via structured output; one command per experiment.

The prompts are the authors' prompts, byte for byte, and the evaluator reproduces the authors'
numbers on their recorded runs — both are checked by tests (see [Tests](#tests)).

The study built on this code asks who should forecast the states in DeLLMa: the LLM's verbal
beliefs, a uniform distribution, or a decisions model (Jev). It is written up in
[`../Notes/`](../Notes/) (Russian, an Obsidian vault; start with `Notes/DeLLMa/DeLLMa — хаб.md`),
and every table it cites is in [`../reports/`](../reports/), each ending with the command that
produces it (see [Results of the study](#results-of-the-study)).

## Method

| Paper | Code |
|---|---|
| Decision problem P = (G, A, C) | `problem.DecisionProblem`, built by `domain.Domain` from `configs/domains/*.yaml` |
| §3.1 State enumeration | `state_variables` in the domain config |
| §3.2 State forecasting, Alg. 1 | `forecasting.Forecaster` (once per domain and LLM, stored in `artifacts/`), `beliefs.BeliefDistribution` |
| §3.3 Utility elicitation, Alg. 2 | `sampling` (variance reduction, overlapping minibatches), `methods.dellma.DeLLMa`, `methods.utility` (Rank2Pairs / One-vs-All, Bradley–Terry) |
| §3.4 Expected utility maximization | `methods.utility.decide_by_expected_utility` |
| §3.4 with the utility table fixed | `methods.fixed_utility` (preset `dellma-fixed-utility`) |
| A state forecast against what happened | `realized.py`, `forecast_table.py` (`dellma forecast-table`) |
| Runs compared on the same problems | `compare.py` (`dellma compare`) |
| Decision rules without an LLM | `rules.py` (`dellma rules`) |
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
| `dellma run ... --seed 3` | another draw of the state samples, in `<method>+seed=3`; the LLM's answers are not seeded |
| `dellma run ... --workers 2` | fewer parallel requests, for a provider that rate-limits them |
| `dellma run ... --artifacts-from gpt-4-1106-preview` | use another LLM's report summary and state forecast |
| `dellma run ... -j jev-1.13` | the Jev model for the methods that ask Jev (preset in `configs/jevs/`) |
| `dellma evaluate RUN` | score again from the saved answers and the run's own config, without LLM calls |
| `dellma report RUN_OR_FOLDER ... [--markdown]` | results table (from saved metrics when up to date) |
| `dellma forecast -d D -l L [--uniform] [-j jev-1.14]` | steps 1–2 only: report summary and state forecast; `--uniform` adds equal probabilities over the values, `-j` the forecast of one Jev preset |
| `dellma forecast-table -d D -l L [-j jev-1.14,jev-1.16] [--stable-band 0.05]` | the cached forecasts next to the realized state: Brier score, log loss, top-1 and confidence of each, and every pair compared on the same variables; no LLM calls. `-j` takes several presets separated by commas (a repeated `-j` keeps the last one) |
| `dellma compare RUN [RUN ...] [--reference RUN] [--variant pairs] [--split-by peach] [--stability]` | runs on the problems they all finished: accuracy and its probability under random choice, paired differences with a bootstrap interval, the exact McNemar test and Holm's correction, how often two runs take the same action; runs that differ by the seed only as mean and SD; `--split-by` also on the problems with and without a product; `--stability` how often the two halves of a run's rankings decide the same |
| `dellma rules -d D -l L [-j jev-1.14] [--stable-band 0.05]` | decision rules that ask no LLM, scored on every problem of the domain: the first action, the statistics of one or of both seasons, and the directions a forecast calls most likely |
| `dellma rankings RUN [RUN ...] [--forecasts uniform,llm,jev] [-j jev-1.14] [--kept 4,8,16] [--variant pairs] [--split-by peach]` | read what DeLLMa runs' saved rankings are worth, without LLM calls: the situations in their tables, what weighing them differently decides, other forecasts' probabilities on the same tables (with their effective sample size and paired differences), what fewer situations per action decide, what the ranker compared and how often it repeated a comparison the same way; runs that differ by the seed only are pooled |
| `dellma import-legacy results_qwen -d agriculture-2021 -l qwen3.7-flash` | import result folders of the original code |

With `--markdown` the analysis commands end with a `## Reproduce` block: the same command, ending
in `--markdown`, so running it again with `> file.md` rewrites a saved table text for text
(`dellma forecast-table` prints the block always, unless `--image` is given).

## Configuration

An experiment is a domain, an LLM, a method and, for methods that ask Jev, a Jev — presets in
`configs/` — plus a seed:

- `configs/domains/` — products, budget, prompts' goal and system message, state variables,
  context source (`usda_report` | `price_history`) and ground truth
  (`next_season_revenue` | `holding_return`). A new domain is a new YAML file; a new kind of data
  is a small class in `context.py` / `ground_truth.py`. The report prompts' domain phrases
  (`context.wording`) and `decision_topic` default to the authors' agriculture texts;
  `configs/domains/degree.yaml` is a small test domain that sets its own.
  `state_values` fixes the values of state variables: the LLM is told to use exactly these, so
  every forecaster and the realized outcome share one grid (`agriculture-2021-grid` and `-grid10`:
  decrease / stable / increase of every price and yield). `stable_band` is the price or yield
  change, as a share, within which the realized state is called stable (0.05 by default).
- `configs/llms/` — model id, provider pinning, reasoning, `structured_output`
  (`json_schema`, or `json_object` for providers without JSON-schema support).
  `deepseek-v4-flash-deepinfra` is `deepseek-v4-flash` through another provider, for when the
  pinned one rate-limits the ranking requests: run it with `--artifacts-from deepseek-v4-flash`
  to decide on the same report summary and state values.
- `configs/methods/` — `zero-shot`, `self-consistency`, `cot`, `dellma` (Pairs + Top1),
  `dellma-naive`, `dellma-fixed-utility`, and the authors' Stocks settings `dellma-stocks`,
  `dellma-naive-stocks`.
  A DeLLMa preset is laid out by the paper's steps, and steps 2 and 3 each say who does them:
  ```yaml
  forecasting: {kind: llm}                # step 2: probabilities of the state values
                                          #   (llm, uniform, jev, jev_oracle, jev_shuffled)
  utility: {kind: llm, temperature: 0.0}  # step 3: who orders the pairs of each minibatch
  ```
  `dellma-uniform` is `dellma` with `forecasting: {kind: uniform}`: a non-informative forecast.

  `kind: jev` hands a step to Jev (TypeSafe AI via routerai's decisions API, `jev.py`, the
  `typesafe-sdk` package, the same `LLM_API_KEY`). Which Jev is chosen with `-j`, like the LLM
  with `-l`: `configs/jevs/` has `jev-1.13`, `jev-1.14`, `jev-1.16` and `clef-2` (`name`,
  `model`); any routerai decisions model works. Runs that ask Jev live in
  `runs/<domain>/<llm>/<jev>/<method>/`, so runs of different Jev models never mix:
  - `dellma-jev-forecasting`: the LLM still enumerates the values; Jev answers one `choice`
    question per variable. Stored as `artifacts/<domain>/<llm>/state_beliefs.<jev>.json` and
    shown as numbers in the ranking prompts.
  - `dellma-jev-utility`: Jev scores every pair of a minibatch on a `very bad … very good` rubric
    (one request per minibatch, the problem statement as its `state`); the pairs are ordered by
    score and aggregated into Pairs / Top1 as usual.
  - `dellma-jev-full`: both steps by Jev; the LLM only enumerates the state values (and writes the
    report summary).
  - `dellma-jev-oracle`, `dellma-jev-shuffled`, `dellma-jev-shuffled-2`: controls for the Jev
    forecast. Each is `dellma-jev-forecasting` with Jev's probabilities reordered over the same
    values, so a difference between them is due to *which* value Jev was confident about, not to
    how confident it was. The oracle gives the realized value of every observed variable Jev's
    largest probability (the two swap places); a shuffled forecast permutes Jev's probabilities
    over the values, one order per `draw`. Stored as
    `artifacts/<domain>/<llm>/state_beliefs.<jev>.oracle.json` and `.shuffled-<draw>.json`.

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

  `dellma-fixed-utility` shows what the state forecast alone does to a decision. The scenarios,
  actions, rankings and aggregations of a finished `dellma-uniform` run are its utility table, and
  nothing is asked again; the expected utility of every action is recomputed on that table once
  per forecast, so only the probabilities of the scenarios change (a scenario weighs the product
  of its values' probabilities). There is one variant per forecast — `uniform/pairs`, `llm/pairs`,
  `jev/pairs`, … — and `uniform` is the source run's own decision. `dellma report` adds three
  tables: on how many problems two forecasts decide differently and how each fares there; the
  effective sample size of each forecast's weights; and the state variables whose probabilities
  alone (the others uniform) change the action. The scenarios were sampled from the uniform
  forecast, so a forecast concentrated on few of them weighs on few: check the effective sample
  size before reading a row. The source must have sampled from the uniform forecast, be finished,
  and use the same domain and forecasting artifacts as this experiment.

  `dellma rankings` reads the tables of finished runs without asking anything. A run's samples and
  rankings are its utility table, and the situations in it were sampled from the run's own
  forecast, so a sample already stands for the probability of its situation: the tables say what
  happens when every situation is weighed once more by that probability (sharper), by its square
  root (flatter), or when every distinct situation counts the same however often it was sampled;
  they also say how many situations a table holds per action, what changes between runs that
  differ by the seed only (the same action, and right in how many of them), and put the tables as
  runs, their seeds pooled, against each other.
  `--forecasts` decides the same tables with other cached forecasts (`llm`, `uniform`, `jev`,
  `oracle`, `shuffled-N`, or another Jev preset by name): a situation then weighs its probability
  under that forecast over the run's own, and the effective sample size next to each accuracy says
  how many situations really carry the decision — three or four for a sharp forecast on a table
  sampled from a diffuse one, which is too few to read. Next to it every table's paired
  difference from the table sampled from the deciding forecast, with its interval, says whether
  other situations decide worse under the same probabilities. `--kept 4,8,16` keeps only that many
  situations per action and seed, drawn at random, and says what each table then decides on
  average: what a run decides with fewer samples, to compare tables that carry a decision on
  equally few situations. `-j` names the preset behind `jev`,
  `oracle` and `shuffled-N` for runs that have none. The last two tables show what the ranker was
  asked (how many comparisons, between how different situations, how many rankings were no
  permutation, how many comparisons the fitted utility reproduces) and how often it gave the same
  order when it compared the same two samples twice.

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
providers refuse JSON mode otherwise), and validated locally. An answer that comes back wrapped
another way (the whole object as a string, the variables spelled with underscores) is unwrapped
first. Invalid answers are asked again;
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
artifacts/<domain>/<llm>/report_summary.json, state_beliefs.json,
                        state_beliefs.<uniform | jev | jev.control>.json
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

## Results of the study

Agriculture-2021, 120 problems, qwen3.7-flash ranks the pairs. Accuracy of DeLLMa-Pairs in %: mean
± SD over seeds 0, 1, 2 where there are three (single runs have none), then on the 63 problems with
peach and the 57 without it.

| Who forecasts the states | Accuracy | By seed | With peach / without |
|---|---|---|---|
| LLM (verbal beliefs; the run of 2026-10-11) | 43.3 | — | 36.5 / 50.9 |
| uniform | 69.7 ± 0.5 | 69.2 / 70.0 / 70.0 | 80.4 / 57.9 |
| Jev-1.14 | **75.0 ± 3.8** | 78.3 / 75.8 / 70.8 | **91.0** / 57.3 |
| oracle (Jev's probabilities, the realized value most likely) | 40.6 ± 0.5 | 40.8 / 40.8 / 40.0 | 7.4 / **77.2** |
| shuffled Jev, draw 1 / draw 2 | 57.5 / 18.3 | — | 46.0 / 70.2 and 17.5 / 19.3 |
| clef-2 (another decisions model) | 65.8 | — | 71.4 / 59.6 |
| Jev-1.16 | 63.3 | — | 88.9 / 35.1 |
| random choice | 30.4 | | |

- Peach is the best action in every problem that contains it. All of Jev-1.14's lead over the
  uniform forecast is there (+10.6 pp); without peach the two are equal, and the oracle is the best.
- As a forecast, Jev-1.14 is not better than the LLM: on the 14 state variables with an observed
  outcome the Brier score is 0.745 against 0.716 (log loss 1.231 against 1.183), and the uniform
  forecast has the best of both (0.667, 1.099).
- The forecast acts through which situations the LLM ranks, not through the weights of the
  expected utility: on a fixed utility table Jev's probabilities decide 52.5 against the uniform's
  69.2; Jev's table under uniform weights decides 70.8 against the uniform table's 75.8; weighing
  any table's situations differently changes nothing significant.
- With deepseek-v4-flash as the ranker the LLM forecast is again worse than the uniform one (31.7
  against 45.0), and the oracle is no better than the LLM (32.5).
- On Stocks all three forecasters are at the level of random choice (25.8 / 24.2 / 28.3 against
  30.4).

The tables behind these numbers are in [`../reports/`](../reports/); each table ends with the
command that produces it (the benchmark survey beside them is text). The runs they read are under `runs/`, which is not committed; the cached
forecasts they read are under `artifacts/`, which are.
- `main/` — the three forecasters with their controls and seeds (calls and cost of every run),
  the same on Stocks, the fixed utility table.
- `controls/` — paired comparisons with and without peach, the seed replicates, two Jev versions,
  deepseek-v4-flash as the ranker, the decision rules that ask no LLM, and what the saved rankings
  decide under other weights and other forecasts, with fewer situations, and how consistently they
  were ranked.
- `forecasting/` — the forecasts against the realized state on three grids of values.
- `exploratory/` — the earlier experiments (Jev zero-shot, CoT with Jev deciding, Jev at either
  step of DeLLMa, more samples), 24.10–3.11.

## Tests

```bash
.venv/bin/pytest -m "not legacy"   # fast suite: 127 tests, ~25 s
.venv/bin/pytest -m legacy         # regression against the gitignored results*/ folders: 10 tests, ~2 min
```

- `test_prompts.py` — prompts equal golden files rendered by the original code (agriculture and
  stocks; zero-shot, CoT, Pairs, Naive, uneven overlaps, forecasting prompts).
- `test_legacy_prompts.py` — every prompt of the `results_qwen` and `results_mistral` runs.
- `test_legacy_metrics.py` — imported legacy runs (qwen, mistral, all authors' runs) get the same
  utilities as the original `evaluate_dellma.py` and the same decision on every problem that is
  not a tie.
- `test_realized.py`, `test_answers.py`, `test_forecast_table.py`, `test_compare.py`,
  `test_rules.py`, `test_fixed_utility.py`, `test_rankings.py` — the realized state and its value
  grids, answers in another wrapping, the forecast table and its pairwise comparisons, the paired
  statistics and tables of `compare`, the decision rules (their accuracy on agriculture-2021 is
  asserted to one decimal), the fixed utility table (decisions per forecast, effective sample size,
  one factor at a time, and its refusals), and the rankings read again (weights, pooling over
  seeds, fewer situations, what the ranker was asked).
