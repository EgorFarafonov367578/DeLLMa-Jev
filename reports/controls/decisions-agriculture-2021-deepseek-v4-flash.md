### pairs: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma/pairs | 120 | 31.7 | 76.6 | 0.409 |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | 120 | 45.0 | 86.1 | <0.001 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | 120 | 32.5 | 82.7 | 0.333 |
| deepseek-v4-flash · dellma/pairs | 120 | 31.7 | 75.6 | 0.409 |
### pairs: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma/pairs | deepseek-v4-flash-deepinfra · dellma-uniform/pairs | 31.7 | 45.0 | -13.3 [-24.2; -2.5] | 0.023 | 0.136 | 14/30 | 48% |
| deepseek-v4-flash-deepinfra · dellma/pairs | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | 31.7 | 32.5 | -0.8 [-10.0; +8.3] | 1.000 | 1.000 | 16/17 | 58% |
| deepseek-v4-flash-deepinfra · dellma/pairs | deepseek-v4-flash · dellma/pairs | 31.7 | 31.7 | +0.0 [-9.2; +9.2] | 1.000 | 1.000 | 15/15 | 69% |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | 45.0 | 32.5 | +12.5 [+1.7; +23.3] | 0.040 | 0.160 | 31/16 | 45% |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | deepseek-v4-flash · dellma/pairs | 45.0 | 31.7 | +13.3 [+2.5; +24.2] | 0.026 | 0.136 | 31/15 | 48% |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | deepseek-v4-flash · dellma/pairs | 32.5 | 31.7 | +0.8 [-8.3; +10.8] | 1.000 | 1.000 | 18/17 | 56% |
### pairs: accuracy with peach and without

| Run | with peach | without peach |
| --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma/pairs | 27.0 (63) | 36.8 (57) |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | 52.4 (63) | 36.8 (57) |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | 7.9 (63) | 59.6 (57) |
| deepseek-v4-flash · dellma/pairs | 30.2 (63) | 33.3 (57) |
### pairs: paired differences with peach and without, A - B

| A | B | with peach: Difference [95% CI], pp | with peach: p | with peach: p (Holm) | without peach: Difference [95% CI], pp | without peach: p | without peach: p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma/pairs | deepseek-v4-flash-deepinfra · dellma-uniform/pairs | -25.4 [-39.7; -11.1] | 0.002 | 0.005 | +0.0 [-15.8; +15.8] | 1.000 | 1.000 |
| deepseek-v4-flash-deepinfra · dellma/pairs | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | +19.0 [+9.5; +28.6] | 0.000 | 0.002 | -22.8 [-36.8; -8.8] | 0.007 | 0.029 |
| deepseek-v4-flash-deepinfra · dellma/pairs | deepseek-v4-flash · dellma/pairs | -3.2 [-14.3; +7.9] | 0.791 | 0.791 | +3.5 [-10.5; +17.5] | 0.804 | 1.000 |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | +44.4 [+31.7; +57.1] | 0.000 | 0.000 | -22.8 [-36.8; -8.8] | 0.004 | 0.022 |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | deepseek-v4-flash · dellma/pairs | +22.2 [+6.3; +38.1] | 0.016 | 0.032 | +3.5 [-10.5; +17.5] | 0.804 | 1.000 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | deepseek-v4-flash · dellma/pairs | -22.2 [-33.3; -12.7] | 0.000 | 0.001 | +26.3 [+12.3; +40.4] | 0.001 | 0.009 |
### Same action from either half of the rankings, % (mean of 5 random splits)

| Run | Same action |
| --- | --- |
| deepseek-v4-flash-deepinfra · dellma/pairs | 50.3 |
| deepseek-v4-flash-deepinfra · dellma/top1 | 43.7 |
| deepseek-v4-flash-deepinfra · dellma-uniform/pairs | 40.7 |
| deepseek-v4-flash-deepinfra · dellma-uniform/top1 | 37.2 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/pairs | 76.8 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle/top1 | 77.7 |
| deepseek-v4-flash · dellma/pairs | 52.5 |
| deepseek-v4-flash · dellma/top1 | 42.8 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma compare \
  runs/agriculture-2021/deepseek-v4-flash-deepinfra/dellma runs/agriculture-2021/deepseek-v4-flash-deepinfra/dellma-uniform runs/agriculture-2021/deepseek-v4-flash-deepinfra/jev-1.14/dellma-jev-oracle runs/agriculture-2021/deepseek-v4-flash/dellma --variant pairs --split-by peach --stability --markdown
```
