### pairs: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/pairs | 120 | 43.3 | 78.5 | 0.001 |
| qwen3.7-flash · dellma-uniform/pairs | 120 | 69.2 | 90.7 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 120 | 78.3 | 94.3 | <0.001 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting/pairs | 120 | 63.3 | 86.7 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 120 | 40.8 | 89.8 | 0.008 |
### pairs: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma/pairs | 69.2 | 43.3 | +25.8 [+15.0; +35.8] | 0.000 | 0.000 | 40/9 | 56% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 69.2 | 78.3 | -9.2 [-18.3; +0.0] | 0.080 | 0.160 | 11/22 | 68% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting/pairs | 69.2 | 63.3 | +5.8 [-5.0; +16.7] | 0.371 | 0.371 | 26/19 | 57% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 69.2 | 40.8 | +28.3 [+16.7; +39.2] | 0.000 | 0.000 | 46/12 | 47% |
### pairs: accuracy with peach and without

| Run | with peach | without peach |
| --- | --- | --- |
| qwen3.7-flash · dellma/pairs | 36.5 (63) | 50.9 (57) |
| qwen3.7-flash · dellma-uniform/pairs | 76.2 (63) | 61.4 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 93.7 (63) | 61.4 (57) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting/pairs | 88.9 (63) | 35.1 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 7.9 (63) | 77.2 (57) |
### pairs: paired differences with peach and without, A - B

| A | B | with peach: Difference [95% CI], pp | with peach: p | with peach: p (Holm) | without peach: Difference [95% CI], pp | without peach: p | without peach: p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma/pairs | +39.7 [+25.4; +54.0] | 0.000 | 0.000 | +10.5 [-3.5; +24.6] | 0.238 | 0.476 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | -17.5 [-28.6; -6.3] | 0.007 | 0.015 | +0.0 [-14.0; +14.0] | 1.000 | 1.000 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting/pairs | -12.7 [-25.4; +0.0] | 0.096 | 0.096 | +26.3 [+10.5; +42.1] | 0.006 | 0.024 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +68.3 [+57.1; +79.4] | 0.000 | 0.000 | -15.8 [-28.1; -3.5] | 0.035 | 0.105 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma compare \
  runs/agriculture-2021/qwen3.7-flash/dellma runs/agriculture-2021/qwen3.7-flash/dellma-uniform runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.16/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle --reference runs/agriculture-2021/qwen3.7-flash/dellma-uniform --variant pairs --split-by peach --markdown
```
