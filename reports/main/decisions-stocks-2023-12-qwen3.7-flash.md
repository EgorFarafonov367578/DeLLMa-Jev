### pairs: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/pairs | 120 | 25.8 | 51.6 | 0.888 |
| qwen3.7-flash · dellma-uniform/pairs | 120 | 24.2 | 50.4 | 0.949 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 120 | 28.3 | 53.6 | 0.722 |
### pairs: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · dellma-uniform/pairs | 25.8 | 24.2 | +1.7 [-4.2; +7.5] | 0.774 | 0.905 | 7/5 | 88% |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 25.8 | 28.3 | -2.5 [-6.7; +0.8] | 0.375 | 0.905 | 1/4 | 95% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 24.2 | 28.3 | -4.2 [-10.8; +1.7] | 0.302 | 0.905 | 5/10 | 86% |
### top1: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/top1 | 120 | 27.5 | 52.7 | 0.787 |
| qwen3.7-flash · dellma-uniform/top1 | 120 | 25.8 | 51.6 | 0.888 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 120 | 31.7 | 55.7 | 0.409 |
### top1: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · dellma-uniform/top1 | 27.5 | 25.8 | +1.7 [-2.5; +5.8] | 0.688 | 0.688 | 4/2 | 92% |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 27.5 | 31.7 | -4.2 [-9.2; +0.8] | 0.180 | 0.359 | 2/7 | 92% |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 25.8 | 31.7 | -5.8 [-12.5; +0.0] | 0.118 | 0.355 | 4/11 | 87% |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma compare \
  runs/stocks-2023-12/qwen3.7-flash/dellma runs/stocks-2023-12/qwen3.7-flash/dellma-uniform runs/stocks-2023-12/qwen3.7-flash/jev-1.14/dellma-jev-forecasting --markdown
```
