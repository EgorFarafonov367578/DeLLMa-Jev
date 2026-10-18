#!/bin/bash
# DeLLMa Agriculture experiments (Fig. 2, left) with the model from .env.
# Rerunning resumes: existing responses are kept.
set -e
cd "$(dirname "$0")"
PY=.venv/bin/python
R=${RESULTS_PATH:-results_qwen}
$PY main.py --dellma_mode zero-shot --results_path $R
$PY main.py --dellma_mode rank --sample_size 50 --results_path $R
$PY main.py --dellma_mode cot --results_path $R
$PY main.py --dellma_mode self-consistency --results_path $R
$PY main.py --dellma_mode rank-minibatch --sample_size 64 --overlap_pct 0.25 --results_path $R
