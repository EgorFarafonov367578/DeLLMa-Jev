| Run | 2 | 3 | 4 | 5 | 6 | 7 | All | Norm. utility | Ties | Problems | Invalid rankings | Calls | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash · zero-shot | 57.1 | 34.3 | 14.3 | 4.8 | 0.0 | 0.0 | 25.0 | 51.3 | 0 | 120/120 | — | 121 | 3.30 |
| deepseek-v4-flash · cot | 61.9 | 40.0 | 25.7 | 9.5 | 14.3 | 0.0 | 32.5 | 56.3 | 0 | 120/120 | — | 361 | 9.87 |
| deepseek-v4-flash · dellma/pairs | 52.4 | 37.1 | 14.3 | 4.8 | 0.0 | 0.0 | 25.0 | 50.3 | 0 | 120/120 | 17/1174 | 1216 | 240.95 |
| deepseek-v4-flash · dellma/top1 | 71.4 | 45.7 | 20.0 | 4.8 | 0.0 | 0.0 | 32.5 | 56.2 | 0 | 120/120 | 17/1174 | 1216 | 240.95 |
| deepseek-v4-flash · jev-1.13 · jev-zero-shot | 61.9 | 51.4 | 31.4 | 14.3 | 0.0 | 0.0 | 37.5 | 58.9 | 0 | 120/120 | — | — | — |
| deepseek-v4-flash · jev-1.13 · cot-jev-v1 | 61.9 | 40.0 | 20.0 | 14.3 | 0.0 | 0.0 | 30.8 | 53.8 | 0 | 120/120 | — | 361 | 2.53 |
| deepseek-v4-flash · jev-1.13 · cot-jev | 61.9 | 31.4 | 8.6 | 4.8 | 0.0 | 0.0 | 23.3 | 49.7 | 1 | 120/120 | — | 607 | 4.78 |
| deepseek-v4-flash · jev-1.13 · dellma-jev/pairs | 66.7 | 40.0 | 17.1 | 4.8 | 0.0 | 0.0 | 29.2 | 54.6 | 0 | 120/120 | 10/1174 | 1193 | 240.94 |
| deepseek-v4-flash · jev-1.13 · dellma-jev/top1 | 66.7 | 37.1 | 20.0 | 9.5 | 0.0 | 0.0 | 30.0 | 55.1 | 0 | 120/120 | 10/1174 | 1193 | 240.94 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-utility/pairs | 66.7 | 45.7 | 31.4 | 19.0 | 14.3 | 0.0 | 38.3 | 60.2 | 0 | 120/120 | 0/1174 | — | — |
| deepseek-v4-flash · jev-1.13 · dellma-jev-utility/top1 | 57.1 | 45.7 | 31.4 | 23.8 | 14.3 | 0.0 | 37.5 | 58.8 | 0 | 120/120 | 0/1174 | — | — |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full/pairs | 66.7 | 48.6 | 34.3 | 23.8 | 14.3 | 0.0 | 40.8 | 61.4 | 0 | 120/120 | 0/1174 | — | — |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full/top1 | 66.7 | 48.6 | 34.3 | 23.8 | 14.3 | 0.0 | 40.8 | 61.4 | 0 | 120/120 | 0/1174 | — | — |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-medium/pairs | 65.0 | 48.6 | 34.3 | 23.8 | 20.0 | — | 41.4 | 61.9 | 0 | 116/120 | 0/2242 | 2265 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-medium/top1 | 65.0 | 48.6 | 34.3 | 23.8 | 20.0 | — | 41.4 | 61.9 | 0 | 116/120 | 0/2242 | 2265 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-small/pairs | 66.7 | 48.6 | 31.4 | 23.8 | 14.3 | 0.0 | 40.0 | 60.9 | 0 | 120/120 | 0/1174 | 1174 | 0.00 |
| deepseek-v4-flash · jev-1.13 · dellma-jev-full-small/top1 | 66.7 | 48.6 | 31.4 | 23.8 | 14.3 | 0.0 | 40.0 | 60.9 | 0 | 120/120 | 0/1174 | 1174 | 0.00 |
| random choice | 50.0 | 33.3 | 25.0 | 20.0 | 16.7 | 14.3 | 30.4 | — | — | — | — | — | — |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma report \
  runs/stocks-2023-12/deepseek-v4-flash/zero-shot runs/stocks-2023-12/deepseek-v4-flash/cot runs/stocks-2023-12/deepseek-v4-flash/dellma runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/jev-zero-shot runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/cot-jev-v1 runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/cot-jev runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/dellma-jev runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/dellma-jev-utility runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/dellma-jev-full runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/dellma-jev-full-medium runs/stocks-2023-12/deepseek-v4-flash/jev-1.13/dellma-jev-full-small --markdown
```
