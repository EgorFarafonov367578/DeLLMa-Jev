| Run | 2 | 3 | 4 | 5 | 6 | 7 | All | Norm. utility | Ties | Problems | Invalid rankings | Calls | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash · cot | 76.2 | 60.0 | 45.7 | 47.6 | 42.9 | 100.0 | 55.8 | 84.5 | 0 | 120/120 | — | 365 | 5.10 |
| deepseek-v4-flash · dellma/pairs | 42.9 | 54.3 | 14.3 | 19.0 | 14.3 | 0.0 | 31.7 | 75.6 | 0 | 120/120 | 7/1174 | 1532 | 35.11 |
| deepseek-v4-flash · dellma/top1 | 47.6 | 48.6 | 11.4 | 23.8 | 14.3 | 0.0 | 30.8 | 77.1 | 0 | 120/120 | 7/1174 | 1532 | 35.11 |
| deepseek-v4-flash · jev-1.13 · cot-jev | 85.7 | 62.9 | 45.7 | 47.6 | 71.4 | 100.0 | 60.0 | 90.9 | 4 | 120/120 | — | 362 | 3.46 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full/pairs | 66.7 | 54.3 | 34.3 | 14.3 | 0.0 | 0.0 | 40.0 | 79.4 | 0 | 120/120 | 0/1174 | 1174 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full/top1 | 52.4 | 57.1 | 42.9 | 33.3 | 14.3 | 0.0 | 45.0 | 79.4 | 0 | 120/120 | 0/1174 | 1174 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-big/pairs | 71.4 | 48.6 | 25.7 | 9.5 | 0.0 | 0.0 | 35.8 | 79.6 | 0 | 120/120 | 0/4702 | 4702 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-big/top1 | 71.4 | 54.3 | 40.0 | 28.6 | 14.3 | 0.0 | 45.8 | 80.1 | 0 | 120/120 | 0/4702 | 4702 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-medium/pairs | 66.7 | 45.7 | 25.7 | 9.5 | 0.0 | 0.0 | 34.2 | 78.6 | 0 | 120/120 | 0/2354 | 2354 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-medium/top1 | 66.7 | 54.3 | 40.0 | 28.6 | 14.3 | 0.0 | 45.0 | 79.4 | 0 | 120/120 | 0/2354 | 2354 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-small/pairs | 66.7 | 51.4 | 34.3 | 28.6 | 14.3 | 0.0 | 42.5 | 79.0 | 0 | 120/120 | 0/1174 | 1174 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-small/top1 | 57.1 | 51.4 | 42.9 | 28.6 | 14.3 | 0.0 | 43.3 | 78.7 | 0 | 120/120 | 0/1174 | 1174 | 0.00 |
| deepseek-v4-flash · jev-1.13 · jev-zero-shot | 71.4 | 57.1 | 37.1 | 28.6 | 14.3 | 0.0 | 45.8 | 91.6 | 0 | 120/120 | — | 120 | 0.00 |
| deepseek-v4-flash · zero-shot | 81.0 | 57.1 | 40.0 | 38.1 | 0.0 | 100.0 | 50.0 | 89.8 | 0 | 120/120 | — | 122 | 1.45 |
| random choice | 50.0 | 33.3 | 25.0 | 20.0 | 16.7 | 14.3 | 30.4 | — | — | — | — | — | — |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma report \
  runs/agriculture-2021/deepseek-v4-flash --markdown
```
