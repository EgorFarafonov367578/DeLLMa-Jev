# Test fixtures

Both fixtures were produced by the **original** implementation, the code of commit `5217db6`
(the authors' code plus the routerai changes, before the refactoring). The tests compare the new
code against them. No fixture was written by hand or by the new code.

| Fixture | Produced by | From |
|---|---|---|
| `golden_prompts/` | `generators/render_golden_prompts.py` | the original `agent/` code rendering prompts; no LLM calls |
| `legacy_metrics.json` | `generators/score_legacy_runs.py` | the original `evaluate_dellma.py` scoring the recorded answers in `results/`, `results_qwen/`, `results_mistral/` |

## golden_prompts/

`<domain>/<method>/<problem>.(txt|json)`; a `.json` holds a list of prompts (minibatches, or the
three chain-of-thought steps).

- Agriculture uses the qwen3.7-flash report summary and state forecast (the files that are now
  `artifacts/agriculture-2021/qwen3.7-flash/`); stocks use the authors' GPT-4 forecast
  (`artifacts/stocks-2023-12/gpt-4-1106-preview/`).
- `zero-shot`, `cot`: the first and the last problem. CoT steps 2–3 embed made-up answers
  (`COT_FACTORS`, `COT_LIKELIHOODS` in the generator and in `test_prompts.py`).
- `dellma` (64 samples per action, minibatch 32, overlap 25% / 50% for stocks), `dellma-naive`
  (50 samples), `dellma-s8-m10-q30` (an overlap that is not a multiple of 1/minibatch): seed 0,
  problems sampled in the canonical order exactly like the original `main.py`; only a few small
  problems are stored because large ones take megabytes.
- `belief-generation.txt`, `report-summary.txt`: the forecasting prompts.

## legacy_metrics.json

Per scored variant (`<results folder>/<domain>/<variant>`): per-problem prediction, optimal action
and utilities, plus accuracy and normalized utility. Bradley–Terry settings are those of the
authors' `results.sh`; the overlap ablations (`pairs-s16-q50`, ...) use the Pairs settings.
Decisions that are ties (all Stocks DeLLMa variants) depend on floating-point noise, so tests
compare utilities everywhere and decisions only where they are not tied.

## Regenerating

```bash
OLD=$(mktemp -d)
git -C .. archive 5217db6 DeLLMa | tar -x -C "$OLD"       # from DeLLMa/, the repository is one level up
cd "$OLD/DeLLMa"
env -u LLM_CACHE_TAG ~/path/to/DeLLMa/.venv/bin/python ~/path/to/DeLLMa/tests/fixtures/generators/render_golden_prompts.py OUT_DIR
for r in results results_qwen results_mistral; do ln -s ~/path/to/DeLLMa/$r $r; done
env -u LLM_CACHE_TAG ~/path/to/DeLLMa/.venv/bin/python ~/path/to/DeLLMa/tests/fixtures/generators/score_legacy_runs.py OUT_FILE
diff -r OUT_DIR ~/path/to/DeLLMa/tests/fixtures/golden_prompts; cmp OUT_FILE ~/path/to/DeLLMa/tests/fixtures/legacy_metrics.json
```

Last checked on 2026-10-18: both regenerated fixtures were byte-identical to the committed ones.
