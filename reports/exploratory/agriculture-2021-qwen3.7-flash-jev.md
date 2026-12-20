| Run | 2 | 3 | 4 | 5 | 6 | 7 | All | Norm. utility | Ties | Problems | Invalid rankings | Calls | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · zero-shot | 76.2 | 40.0 | 20.0 | 9.5 | 0.0 | 0.0 | 32.5 | 84.5 | 0 | 120/120 | — | — | — |
| qwen3.7-flash · cot | 57.1 | 60.0 | 37.1 | 23.8 | 14.3 | 0.0 | 43.3 | 79.9 | 0 | 120/120 | — | — | — |
| qwen3.7-flash · dellma/pairs | 28.6 | 51.4 | 54.3 | 23.8 | 57.1 | 0.0 | 43.3 | 78.5 | 0 | 120/120 | 296/1174 | — | — |
| qwen3.7-flash · dellma/top1 | 19.0 | 45.7 | 42.9 | 14.3 | 42.9 | 0.0 | 34.2 | 75.7 | 0 | 120/120 | 296/1174 | — | — |
| qwen3.7-flash · jev-1.13 · jev-zero-shot | 71.4 | 57.1 | 37.1 | 23.8 | 0.0 | 0.0 | 44.2 | 89.6 | 0 | 120/120 | — | — | — |
| qwen3.7-flash · jev-1.13 · cot-jev-v1 | 71.4 | 57.1 | 45.7 | 28.6 | 28.6 | 100.0 | 50.0 | 84.2 | 1 | 120/120 | — | 360 | 2.77 |
| random choice | 50.0 | 33.3 | 25.0 | 20.0 | 16.7 | 14.3 | 30.4 | — | — | — | — | — | — |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma report \
  runs/agriculture-2021/qwen3.7-flash/zero-shot runs/agriculture-2021/qwen3.7-flash/cot runs/agriculture-2021/qwen3.7-flash/dellma runs/agriculture-2021/qwen3.7-flash/jev-1.13/jev-zero-shot runs/agriculture-2021/qwen3.7-flash/jev-1.13/cot-jev-v1 --markdown
```
