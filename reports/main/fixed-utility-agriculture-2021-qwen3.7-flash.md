| Run | 2 | 3 | 4 | 5 | 6 | 7 | All | Norm. utility | Ties | Problems | Invalid rankings | Calls | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · jev-1.14 · dellma-fixed-utility/uniform/pairs | 57.1 | 65.7 | 77.1 | 66.7 | 100.0 | 0.0 | 69.2 | 90.7 | 0 | 120/120 | 347/1174 | — | — |
| qwen3.7-flash · jev-1.14 · dellma-fixed-utility/llm/pairs | 42.9 | 68.6 | 74.3 | 71.4 | 85.7 | 0.0 | 66.7 | 89.7 | 0 | 120/120 | 347/1174 | — | — |
| qwen3.7-flash · jev-1.14 · dellma-fixed-utility/jev/pairs | 42.9 | 60.0 | 60.0 | 38.1 | 57.1 | 0.0 | 52.5 | 83.8 | 0 | 120/120 | 347/1174 | — | — |
| qwen3.7-flash · jev-1.14 · dellma-fixed-utility/uniform/top1 | 47.6 | 71.4 | 60.0 | 71.4 | 85.7 | 0.0 | 64.2 | 87.8 | 0 | 120/120 | 347/1174 | — | — |
| qwen3.7-flash · jev-1.14 · dellma-fixed-utility/llm/top1 | 57.1 | 65.7 | 62.9 | 52.4 | 85.7 | 0.0 | 61.7 | 87.7 | 0 | 120/120 | 347/1174 | — | — |
| qwen3.7-flash · jev-1.14 · dellma-fixed-utility/jev/top1 | 47.6 | 54.3 | 48.6 | 33.3 | 42.9 | 0.0 | 46.7 | 81.2 | 0 | 120/120 | 347/1174 | — | — |
| random choice | 50.0 | 33.3 | 25.0 | 20.0 | 16.7 | 14.3 | 30.4 | — | — | — | — | — | — |
### dellma-fixed-utility: action changed by the forecast

| Aggregation | Forecast | Against | Action changed | Correct on changed | Norm. utility on changed |
| --- | --- | --- | --- | --- | --- |
| pairs | llm | uniform | 14/120 | 4 / 7 | 74.7 / 82.9 |
| pairs | jev | uniform | 46/120 | 11 / 31 | 72.6 / 90.5 |
| pairs | jev | llm | 44/120 | 12 / 29 | 74.3 / 90.4 |
| top1 | llm | uniform | 24/120 | 8 / 11 | 78.9 / 79.8 |
| top1 | jev | uniform | 51/120 | 11 / 32 | 71.2 / 86.9 |
| top1 | jev | llm | 48/120 | 11 / 29 | 71.1 / 87.2 |
### dellma-fixed-utility: effective sample size of the forecasts

| Forecast | Median | Min | Max |
| --- | --- | --- | --- |
| uniform | 64.0 | 64.0 | 64.0 |
| llm | 45.2 | 31.2 | 54.5 |
| jev | 2.9 | 1.0 | 15.7 |
### dellma-fixed-utility: one factor at a time, pairs

| Forecast | Problems changed | Factors that most often change the action |
| --- | --- | --- |
| llm | 13/120 | grapefruit price change 6/63, climate condition 5/120, supply chain disruptions 5/120, grape price change 3/63, grape yield change 3/63 |
| jev | 62/120 | supply chain disruptions 22/120, climate condition 21/120, grape price change 16/63, pear price change 16/63, avocado price change 12/63 |
### dellma-fixed-utility: one factor at a time, top1

| Forecast | Problems changed | Factors that most often change the action |
| --- | --- | --- |
| llm | 32/120 | supply chain disruptions 13/120, avocado price change 10/63, climate condition 7/120, avocado yield change 6/63, grape price change 6/63 |
| jev | 82/120 | supply chain disruptions 32/120, climate condition 25/120, avocado price change 22/63, apple yield change 20/63, grapefruit yield change 19/63 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma report \
  runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-fixed-utility --markdown
```
