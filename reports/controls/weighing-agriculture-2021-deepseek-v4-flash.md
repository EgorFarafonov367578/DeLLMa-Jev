### Situations per action in the tables (means over problems)

| Table sampled from | Samples | Distinct situations | Effective situations |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 64.0 | 63.5 | 63.1 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 64.0 | 63.1 | 62.3 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 64.0 | 52.1 | 43.6 |
### pairs: the same tables, their situations weighed differently; accuracy on the 120 problems every table has

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 45.0 | 45.0 | 45.0 | 45.0 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 27.5 | 31.7 | 30.0 | 31.7 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 33.3 | 32.5 | 30.8 | 30.8 |
### pairs: the tables as runs, seeds pooled, against each other; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | deepseek-v4-flash-deepinfra · dellma, from llm | +13.3 [+2.5; +24.2], p 0.068 | 30/14 |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | +12.5 [+1.7; +23.3], p 0.080 | 31/16 |
| deepseek-v4-flash-deepinfra · dellma, from llm | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | -0.8 [-10.0; +8.3], p 1.000 | 16/17 |
### pairs: paired differences against the run itself, pp [95% CI]; exact test, Holm within a row

| Table sampled from | Sharper: squared - run | Flatter: square root - run | Every situation equal - run |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | +0.0 [+0.0; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 |
| deepseek-v4-flash-deepinfra · dellma, from llm | -4.2 [-9.2; +0.8], p 0.539 | -1.7 [-5.8; +2.5], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | +0.8 [-2.5; +5.0], p 1.000 | -1.7 [-6.7; +2.5], p 1.000 | -1.7 [-4.2; +0.0], p 1.000 |
### pairs: situations weighed differently, problems with peach

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 52.4 | 52.4 | 52.4 | 52.4 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 19.0 | 27.0 | 27.0 | 27.0 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 9.5 | 7.9 | 9.5 | 6.3 |
### pairs: the tables as runs, seeds pooled, against each other, problems with peach; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | deepseek-v4-flash-deepinfra · dellma, from llm | +25.4 [+11.1; +39.7], p 0.002 | 20/4 |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | +44.4 [+31.7; +57.1], p 0.000 | 28/0 |
| deepseek-v4-flash-deepinfra · dellma, from llm | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | +19.0 [+9.5; +28.6], p 0.001 | 12/0 |
### pairs: situations weighed differently, problems without peach

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 36.8 | 36.8 | 36.8 | 36.8 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 36.8 | 36.8 | 33.3 | 36.8 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 59.6 | 59.6 | 54.4 | 57.9 |
### pairs: the tables as runs, seeds pooled, against each other, problems without peach; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | deepseek-v4-flash-deepinfra · dellma, from llm | +0.0 [-15.8; +15.8], p 1.000 | 10/10 |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | -22.8 [-36.8; -8.8], p 0.013 | 3/16 |
| deepseek-v4-flash-deepinfra · dellma, from llm | deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | -22.8 [-36.8; -8.8], p 0.014 | 4/17 |
### pairs: another forecast's probabilities on the same tables; accuracy (effective sample size) on the 120 problems every table has

| Table sampled from | Decided with uniform | Decided with llm | Decided with oracle |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 45.0 (64.0) | 43.3 (27.4) | 32.5 (3.4) |
| deepseek-v4-flash-deepinfra · dellma, from llm | 31.7 (26.2) | 31.7 (64.0) | 28.3 (4.1) |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 31.7 (4.8) | 31.7 (5.2) | 32.5 (64.0) |
### pairs: another forecast's probabilities on the same tables, against the table sampled from the deciding forecast; pp [95% CI]; exact test, Holm within a column

| Table sampled from | Decided with uniform | Decided with llm | Decided with oracle |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | — | +11.7 [+0.8; +22.5], p 0.098 | +0.0 [-10.8; +10.8], p 1.000 |
| deepseek-v4-flash-deepinfra · dellma, from llm | -13.3 [-23.3; -3.3], p 0.039 | — | -4.2 [-14.2; +5.8], p 1.000 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | -13.3 [-24.2; -2.5], p 0.039 | +0.0 [-10.0; +10.0], p 1.000 | — |
### pairs: other forecasts' probabilities, problems with peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with oracle |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 52.4 (64.0) | 50.8 (27.4) | 30.2 (3.4) |
| deepseek-v4-flash-deepinfra · dellma, from llm | 28.6 (26.2) | 27.0 (64.0) | 28.6 (4.1) |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 12.7 (4.8) | 12.7 (5.2) | 7.9 (64.0) |
### pairs: other forecasts' probabilities, against the table sampled from the deciding forecast, problems with peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with oracle |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | — | +23.8 [+9.5; +38.1], p 0.008 | +22.2 [+11.1; +34.9], p 0.002 |
| deepseek-v4-flash-deepinfra · dellma, from llm | -23.8 [-38.1; -9.5], p 0.004 | — | +20.6 [+9.5; +31.7], p 0.002 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | -39.7 [-52.4; -25.4], p 0.000 | -14.3 [-27.0; -1.6], p 0.049 | — |
### pairs: other forecasts' probabilities, problems without peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with oracle |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 36.8 (64.0) | 35.1 (27.4) | 35.1 (3.4) |
| deepseek-v4-flash-deepinfra · dellma, from llm | 35.1 (26.2) | 36.8 (64.0) | 28.1 (4.1) |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 52.6 (4.8) | 52.6 (5.2) | 59.6 (64.0) |
### pairs: other forecasts' probabilities, against the table sampled from the deciding forecast, problems without peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with oracle |
| --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | — | -1.8 [-17.5; +14.0], p 1.000 | -24.6 [-40.4; -8.8], p 0.009 |
| deepseek-v4-flash-deepinfra · dellma, from llm | -1.8 [-15.8; +12.3], p 1.000 | — | -31.6 [-47.4; -15.8], p 0.001 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | +15.8 [+1.8; +29.8], p 0.127 | +15.8 [+0.0; +31.6], p 0.186 | — |
### pairs: the same tables with only some of their situations carrying the decision, per action and seed, drawn at random; accuracy (mean over 200 draws) on the 120 problems every table has

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 34.9 | 36.8 | 39.0 | 41.6 | 44.6 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 32.3 | 31.7 | 30.7 | 30.2 | 29.9 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 31.1 | 30.7 | 30.6 | 30.8 | 30.6 |
### pairs: fewer situations carrying the decision, problems with peach

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 36.4 | 40.1 | 44.0 | 48.1 | 52.6 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 29.4 | 28.9 | 28.1 | 27.4 | 26.6 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 13.3 | 11.7 | 10.0 | 9.2 | 8.0 |
### pairs: fewer situations carrying the decision, problems without peach

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 33.1 | 33.1 | 33.4 | 34.5 | 35.7 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 35.6 | 34.8 | 33.6 | 33.3 | 33.5 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 50.8 | 51.7 | 53.3 | 54.8 | 55.6 |
### pairs: what the ranker was asked, per problem; the compared pairs by how many state variables their two situations differ in, %

| Table sampled from | Pairs compared | Differ in 0 | Differ in 1 | Differ in 2 | Differ in 3-4 | Differ in 5+ | Invalid rankings | Fit reproduces, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 4659 | 1.1 | 0.2 | 1.3 | 13.3 | 84.1 | 1/1174 | 89.4 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 4649 | 1.1 | 0.4 | 2.0 | 17.1 | 79.4 | 6/1174 | 89.6 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 4638 | 2.0 | 5.0 | 12.8 | 40.9 | 39.3 | 11/1174 | 90.2 |
### pairs: a comparison made twice gives the same order again, % (repeated pairs per problem)

| Table sampled from | Different actions: repeated | same order, differ in 0 | same order, differ in 1 | same order, differ in 2 | same order, differ in 3-4 | same order, differ in 5+ | Same action: repeated | same order, differ in 0 | same order, differ in 1 | same order, differ in 2 | same order, differ in 3-4 | same order, differ in 5+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-deepinfra · dellma-uniform, from uniform | 180.8 | 64.9 | 63.0 | 61.7 | 63.5 | 62.9 | 64.8 | 100.0 | 92.6 | 79.1 | 76.3 | 73.4 |
| deepseek-v4-flash-deepinfra · dellma, from llm | 180.3 | 66.4 | 56.6 | 64.8 | 60.0 | 62.6 | 64.7 | 100.0 | 71.7 | 76.0 | 71.9 | 74.1 |
| deepseek-v4-flash-deepinfra · jev-1.14 · dellma-jev-oracle, from oracle | 179.4 | 68.3 | 65.6 | 67.2 | 66.6 | 64.7 | 64.4 | 96.1 | 75.3 | 75.1 | 77.8 | 78.8 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma rankings \
  runs/agriculture-2021/deepseek-v4-flash-deepinfra/dellma-uniform runs/agriculture-2021/deepseek-v4-flash-deepinfra/dellma runs/agriculture-2021/deepseek-v4-flash-deepinfra/jev-1.14/dellma-jev-oracle --forecasts uniform,llm,oracle --jev jev-1.14 --kept 2,4,8,16,32 --variant pairs --split-by peach --markdown
```
