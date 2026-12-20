### Situations per action in the tables (means over problems)

| Table sampled from | Samples | Distinct situations | Effective situations |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 64.0 | 63.4 | 62.9 |
| qwen3.7-flash · dellma, from llm | 64.0 | 63.5 | 63.0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 64.0 | 49.4 | 39.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 64.0 | 49.5 | 40.1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 64.0 | 49.4 | 39.6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 64.0 | 49.5 | 40.2 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 64.0 | 53.5 | 45.7 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 64.0 | 32.2 | 19.0 |
### top1: the same tables run again with another seed; problems right in k of the seeds

| Table sampled from | Seeds | Same action in every seed, % | Right in 0 | Right in 1 | Right in 2 | Right in 3 |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 0, 1, 2 | 48.3 | 19 | 18 | 36 | 47 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 0, 1, 2 | 84.2 | 23 | 6 | 13 | 78 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 0, 1, 2 | 81.7 | 64 | 7 | 6 | 43 |
### top1: the same tables, their situations weighed differently; accuracy on the 120 problems every table has

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 71.7 | 71.7 | 71.7 | 71.7 |
| qwen3.7-flash · dellma, from llm | 29.2 | 34.2 | 32.5 | 34.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 71.7 | 79.2 | 72.5 | 77.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 42.5 | 41.7 | 39.2 | 38.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 45.8 | 50.0 | 50.8 | 50.0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 10.8 | 10.8 | 15.0 | 11.7 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 52.5 | 56.7 | 63.3 | 56.7 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 68.3 | 65.8 | 63.3 | 64.2 |
### top1: the tables as runs, seeds pooled, against each other; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · dellma, from llm | +37.5 [+27.5; +47.5], p 0.000 | 49/4 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -7.5 [-15.8; +0.8], p 0.448 | 8/17 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +30.0 [+17.5; +42.5], p 0.000 | 52/16 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +21.7 [+8.3; +34.2], p 0.022 | 46/20 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +60.8 [+50.8; +70.0], p 0.000 | 76/3 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +15.0 [+5.8; +24.2], p 0.039 | 27/9 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +5.8 [-2.5; +14.2], p 0.563 | 18/11 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -45.0 [-55.0; -35.0], p 0.000 | 3/57 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -7.5 [-17.5; +2.5], p 0.563 | 14/23 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -15.8 [-25.8; -5.8], p 0.049 | 12/31 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +23.3 [+13.3; +33.3], p 0.000 | 36/8 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -22.5 [-32.5; -13.3], p 0.000 | 7/34 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -31.7 [-43.3; -20.0], p 0.000 | 13/51 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +37.5 [+25.0; +49.2], p 0.000 | 59/14 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +29.2 [+16.7; +41.7], p 0.001 | 53/18 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +68.3 [+58.3; +77.5], p 0.000 | 86/4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +22.5 [+14.2; +30.8], p 0.000 | 29/2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +13.3 [+7.5; +20.0], p 0.000 | 16/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -8.3 [-15.0; -2.5], p 0.149 | 3/13 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +30.8 [+20.0; +41.7], p 0.000 | 45/8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -15.0 [-26.7; -3.3], p 0.140 | 17/35 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -24.2 [-38.3; -10.0], p 0.022 | 27/56 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +39.2 [+29.2; +49.2], p 0.000 | 52/5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -6.7 [-18.3; +5.0], p 0.563 | 23/31 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -15.8 [-30.0; -1.7], p 0.269 | 31/50 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -45.8 [-56.7; -34.2], p 0.000 | 8/63 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -55.0 [-65.8; -44.2], p 0.000 | 7/73 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -9.2 [-19.2; +0.0], p 0.448 | 12/23 |
### top1: paired differences against the run itself, pp [95% CI]; exact test, Holm within a row

| Table sampled from | Sharper: squared - run | Flatter: square root - run | Every situation equal - run |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | +0.0 [+0.0; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 |
| qwen3.7-flash · dellma, from llm | -5.0 [-11.7; +1.7], p 0.714 | -1.7 [-4.2; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -7.5 [-12.5; -3.3], p 0.012 | -6.7 [-11.7; -2.5], p 0.016 | -1.7 [-4.2; +0.0], p 0.500 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +0.8 [-2.5; +5.0], p 1.000 | -2.5 [-7.5; +2.5], p 1.000 | -3.3 [-7.5; +0.0], p 0.656 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -4.2 [-10.0; +1.7], p 0.801 | +0.8 [-5.8; +6.7], p 1.000 | +0.0 [-5.0; +4.2], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +0.0 [-5.8; +5.8], p 1.000 | +4.2 [-0.8; +10.0], p 0.680 | +0.8 [-1.7; +3.3], p 1.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -4.2 [-10.8; +2.5], p 0.665 | +6.7 [+0.0; +13.3], p 0.289 | +0.0 [-5.0; +5.0], p 1.000 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +2.5 [+0.0; +5.8], p 0.750 | -2.5 [-7.5; +2.5], p 1.000 | -1.7 [-6.7; +2.5], p 1.000 |
### top1: situations weighed differently, problems with peach

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 85.7 | 85.7 | 85.7 | 85.7 |
| qwen3.7-flash · dellma, from llm | 19.0 | 25.4 | 25.4 | 25.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 95.2 | 100.0 | 93.7 | 98.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 6.3 | 6.3 | 11.1 | 7.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 17.5 | 19.0 | 28.6 | 23.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 6.3 | 7.9 | 14.3 | 6.3 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 57.1 | 61.9 | 66.7 | 61.9 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 95.2 | 95.2 | 93.7 | 95.2 |
### top1: the tables as runs, seeds pooled, against each other, problems with peach; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · dellma, from llm | +60.3 [+47.6; +71.4], p 0.000 | 38/0 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -14.3 [-23.8; -6.3], p 0.031 | 0/9 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +79.4 [+68.3; +88.9], p 0.000 | 50/0 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +66.7 [+52.4; +79.4], p 0.000 | 45/3 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +77.8 [+65.1; +88.9], p 0.000 | 51/2 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +23.8 [+11.1; +36.5], p 0.007 | 17/2 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -9.5 [-19.0; +0.0], p 0.461 | 2/8 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -74.6 [-84.1; -63.5], p 0.000 | 0/47 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +19.0 [+9.5; +30.2], p 0.016 | 13/1 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +6.3 [-6.3; +19.0], p 0.961 | 11/7 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +17.5 [+6.3; +30.2], p 0.076 | 14/3 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -36.5 [-49.2; -23.8], p 0.000 | 2/25 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -69.8 [-81.0; -58.7], p 0.000 | 0/44 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +93.7 [+87.3; +98.4], p 0.000 | 59/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +81.0 [+71.4; +90.5], p 0.000 | 51/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +92.1 [+84.1; +98.4], p 0.000 | 58/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +38.1 [+27.0; +50.8], p 0.000 | 24/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +4.8 [+0.0; +11.1], p 0.750 | 3/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -12.7 [-20.6; -4.8], p 0.055 | 0/8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -1.6 [-11.1; +7.9], p 1.000 | 4/5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -55.6 [-68.3; -42.9], p 0.000 | 0/35 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -88.9 [-95.2; -81.0], p 0.000 | 0/56 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +11.1 [+0.0; +22.2], p 0.461 | 10/3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -42.9 [-57.1; -28.6], p 0.000 | 3/30 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -76.2 [-87.3; -63.5], p 0.000 | 1/49 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -54.0 [-68.3; -39.7], p 0.000 | 3/37 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -87.3 [-95.2; -77.8], p 0.000 | 1/56 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -33.3 [-46.0; -20.6], p 0.000 | 1/22 |
### top1: situations weighed differently, problems without peach

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 56.1 | 56.1 | 56.1 | 56.1 |
| qwen3.7-flash · dellma, from llm | 40.4 | 43.9 | 40.4 | 43.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 45.6 | 56.1 | 49.1 | 54.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 82.5 | 80.7 | 70.2 | 71.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 77.2 | 84.2 | 75.4 | 78.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 15.8 | 14.0 | 15.8 | 17.5 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 47.4 | 50.9 | 59.6 | 50.9 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 38.6 | 33.3 | 29.8 | 29.8 |
### top1: the tables as runs, seeds pooled, against each other, problems without peach; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · dellma, from llm | +12.3 [+0.0; +24.6], p 0.829 | 11/4 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | +0.0 [-14.0; +14.0], p 1.000 | 8/8 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -24.6 [-38.6; -10.5], p 0.017 | 2/16 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -28.1 [-40.4; -15.8], p 0.002 | 1/17 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +42.1 [+28.1; +56.1], p 0.000 | 25/1 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +5.3 [-8.8; +19.3], p 1.000 | 10/7 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +22.8 [+8.8; +36.8], p 0.049 | 16/3 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -12.3 [-24.6; +0.0], p 0.738 | 3/10 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -36.8 [-50.9; -22.8], p 0.000 | 1/22 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -40.4 [-54.4; -26.3], p 0.000 | 1/24 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +29.8 [+14.0; +45.6], p 0.018 | 22/5 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -7.0 [-19.3; +5.3], p 1.000 | 5/9 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +10.5 [-5.3; +26.3], p 1.000 | 13/7 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -24.6 [-35.1; -14.0], p 0.002 | 0/14 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -28.1 [-42.1; -14.0], p 0.006 | 2/18 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +42.1 [+26.3; +57.9], p 0.000 | 28/4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +5.3 [-3.5; +14.0], p 1.000 | 5/2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +22.8 [+12.3; +33.3], p 0.004 | 13/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -3.5 [-14.0; +5.3], p 1.000 | 3/5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +66.7 [+50.9; +80.7], p 0.000 | 41/3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +29.8 [+17.5; +42.1], p 0.000 | 17/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +47.4 [+35.1; +59.6], p 0.000 | 27/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +70.2 [+56.1; +82.5], p 0.000 | 42/2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +33.3 [+21.1; +47.4], p 0.000 | 20/1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +50.9 [+36.8; +64.9], p 0.000 | 30/1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -36.8 [-52.6; -21.1], p 0.003 | 5/26 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -19.3 [-35.1; -3.5], p 0.312 | 6/17 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +17.5 [+7.0; +28.1], p 0.063 | 11/1 |
### top1: another forecast's probabilities on the same tables; accuracy (effective sample size) on the 120 problems every table has

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 71.7 (64.0) | 70.8 (45.7) | 59.2 (2.9) | 48.3 (3.1) | 49.2 (3.2) | 38.3 (2.9) | 55.0 (4.1) | 47.5 (1.7) |
| qwen3.7-flash · dellma, from llm | 32.5 (44.6) | 34.2 (64.0) | 35.0 (3.4) | 29.2 (3.7) | 25.8 (3.0) | 35.0 (2.5) | 35.0 (5.0) | 33.3 (1.8) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 64.2 (3.8) | 65.0 (4.5) | 79.2 (64.0) | 64.2 (4.4) | 55.8 (2.0) | 48.3 (1.8) | 71.7 (15.6) | 72.5 (9.6) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 40.0 (4.0) | 35.8 (4.1) | 41.7 (4.0) | 41.7 (64.0) | 33.3 (2.0) | 35.8 (1.7) | 39.2 (3.7) | 41.7 (2.3) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 42.5 (3.5) | 41.7 (3.8) | 36.7 (2.5) | 32.5 (2.6) | 50.0 (64.0) | 40.0 (1.7) | 43.3 (2.5) | 32.5 (1.7) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 19.2 (4.2) | 20.0 (3.3) | 31.7 (1.8) | 26.7 (1.9) | 25.8 (2.3) | 10.8 (64.0) | 28.3 (2.3) | 20.0 (1.0) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 56.7 (4.0) | 59.2 (4.7) | 58.3 (17.1) | 55.8 (3.6) | 40.0 (1.9) | 35.0 (1.8) | 56.7 (64.0) | 58.3 (9.9) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 50.0 (3.7) | 54.2 (4.4) | 62.5 (10.5) | 51.7 (2.7) | 36.7 (2.0) | 38.3 (1.8) | 59.2 (12.1) | 65.8 (64.0) |
### top1: another forecast's probabilities on the same tables, against the table sampled from the deciding forecast; pp [95% CI]; exact test, Holm within a column

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | — | +36.7 [+27.5; +46.7], p 0.000 | -20.0 [-30.0; -10.0], p 0.000 | +6.7 [-5.8; +19.2], p 0.405 | -0.8 [-12.5; +10.8], p 1.000 | +27.5 [+18.3; +36.7], p 0.000 | -1.7 [-12.5; +8.3], p 1.000 | -18.3 [-29.2; -8.3], p 0.004 |
| qwen3.7-flash · dellma, from llm | -39.2 [-49.2; -28.3], p 0.000 | — | -44.2 [-54.2; -34.2], p 0.000 | -12.5 [-23.3; -2.5], p 0.126 | -24.2 [-35.0; -12.5], p 0.001 | +24.2 [+14.2; +34.2], p 0.000 | -21.7 [-32.5; -10.8], p 0.002 | -32.5 [-44.2; -20.8], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -7.5 [-16.7; +1.7], p 0.163 | +30.8 [+20.0; +41.7], p 0.000 | — | +22.5 [+10.8; +34.2], p 0.002 | +5.8 [-5.8; +17.5], p 0.802 | +37.5 [+26.7; +48.3], p 0.000 | +15.0 [+5.8; +24.2], p 0.011 | +6.7 [+0.0; +13.3], p 0.193 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -31.7 [-44.2; -18.3], p 0.000 | +1.7 [-8.3; +11.7], p 0.875 | -37.5 [-49.2; -25.8], p 0.000 | — | -16.7 [-25.8; -7.5], p 0.004 | +25.0 [+15.0; +35.0], p 0.000 | -17.5 [-28.3; -6.7], p 0.012 | -24.2 [-35.8; -12.5], p 0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -29.2 [-40.8; -16.7], p 0.000 | +7.5 [-3.3; +18.3], p 0.465 | -42.5 [-53.3; -31.7], p 0.000 | -9.2 [-20.0; +1.7], p 0.405 | — | +29.2 [+19.2; +39.2], p 0.000 | -13.3 [-25.0; -1.7], p 0.109 | -33.3 [-45.0; -21.7], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -52.5 [-62.5; -42.5], p 0.000 | -14.2 [-25.0; -3.3], p 0.048 | -47.5 [-58.3; -35.8], p 0.000 | -15.0 [-25.8; -4.2], p 0.080 | -24.2 [-35.8; -12.5], p 0.001 | — | -28.3 [-40.0; -16.7], p 0.000 | -45.8 [-56.7; -34.2], p 0.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -15.0 [-25.8; -4.2], p 0.023 | +25.0 [+14.2; +35.8], p 0.000 | -20.8 [-28.3; -13.3], p 0.000 | +14.2 [+2.5; +25.8], p 0.120 | -10.0 [-22.5; +2.5], p 0.423 | +24.2 [+15.0; +33.3], p 0.000 | — | -7.5 [-17.5; +1.7], p 0.193 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -21.7 [-31.7; -11.7], p 0.000 | +20.0 [+7.5; +31.7], p 0.009 | -16.7 [-24.2; -9.2], p 0.000 | +10.0 [-3.3; +23.3], p 0.405 | -13.3 [-26.7; +0.0], p 0.272 | +27.5 [+16.7; +38.3], p 0.000 | +2.5 [-6.7; +11.7], p 1.000 | — |
### top1: other forecasts' probabilities, problems with peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 85.7 (64.0) | 84.1 (45.7) | 73.0 (2.9) | 54.0 (3.1) | 49.2 (3.2) | 49.2 (2.9) | 65.1 (4.1) | 63.5 (1.7) |
| qwen3.7-flash · dellma, from llm | 27.0 (44.6) | 25.4 (64.0) | 33.3 (3.4) | 25.4 (3.7) | 22.2 (3.0) | 38.1 (2.5) | 28.6 (5.0) | 34.9 (1.8) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 76.2 (3.8) | 77.8 (4.5) | 100.0 (64.0) | 71.4 (4.4) | 58.7 (2.0) | 57.1 (1.8) | 88.9 (15.6) | 90.5 (9.6) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 15.9 (4.0) | 14.3 (4.1) | 17.5 (4.0) | 6.3 (64.0) | 11.1 (2.0) | 27.0 (1.7) | 11.1 (3.7) | 28.6 (2.3) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 33.3 (3.5) | 36.5 (3.8) | 30.2 (2.5) | 30.2 (2.6) | 19.0 (64.0) | 36.5 (1.7) | 36.5 (2.5) | 31.7 (1.7) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 22.2 (4.2) | 22.2 (3.3) | 31.7 (1.8) | 23.8 (1.9) | 23.8 (2.3) | 7.9 (64.0) | 25.4 (2.3) | 15.9 (1.0) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 58.7 (4.0) | 61.9 (4.7) | 68.3 (17.1) | 57.1 (3.6) | 44.4 (1.9) | 34.9 (1.8) | 61.9 (64.0) | 66.7 (9.9) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 66.7 (3.7) | 79.4 (4.4) | 85.7 (10.5) | 63.5 (2.7) | 52.4 (2.0) | 50.8 (1.8) | 82.5 (12.1) | 95.2 (64.0) |
### top1: other forecasts' probabilities, against the table sampled from the deciding forecast, problems with peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | — | +58.7 [+46.0; +69.8], p 0.000 | -27.0 [-38.1; -15.9], p 0.000 | +47.6 [+34.9; +60.3], p 0.000 | +30.2 [+14.3; +46.0], p 0.007 | +41.3 [+27.0; +54.0], p 0.000 | +3.2 [-9.5; +15.9], p 0.815 | -31.7 [-44.4; -19.0], p 0.000 |
| qwen3.7-flash · dellma, from llm | -58.7 [-69.8; -46.0], p 0.000 | — | -66.7 [-77.8; -54.0], p 0.000 | +19.0 [+9.5; +30.2], p 0.004 | +3.2 [-9.5; +15.9], p 1.000 | +30.2 [+17.5; +44.4], p 0.001 | -33.3 [-47.6; -19.0], p 0.000 | -60.3 [-73.0; -47.6], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -9.5 [-22.2; +3.2], p 0.210 | +52.4 [+38.1; +66.7], p 0.000 | — | +65.1 [+52.4; +76.2], p 0.000 | +39.7 [+25.4; +54.0], p 0.000 | +49.2 [+34.9; +63.5], p 0.000 | +27.0 [+12.7; +41.3], p 0.004 | -4.8 [-11.1; +0.0], p 0.250 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -69.8 [-82.5; -57.1], p 0.000 | -11.1 [-23.8; +1.6], p 0.430 | -82.5 [-92.1; -73.0], p 0.000 | — | -7.9 [-20.6; +3.2], p 0.905 | +19.0 [+4.8; +33.3], p 0.017 | -50.8 [-63.5; -38.1], p 0.000 | -66.7 [-79.4; -54.0], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -52.4 [-66.7; -38.1], p 0.000 | +11.1 [-3.2; +25.4], p 0.430 | -69.8 [-81.0; -58.7], p 0.000 | +23.8 [+14.3; +34.9], p 0.000 | — | +28.6 [+15.9; +42.9], p 0.001 | -25.4 [-39.7; -9.5], p 0.011 | -63.5 [-74.6; -50.8], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -63.5 [-76.2; -49.2], p 0.000 | -3.2 [-15.9; +9.5], p 0.815 | -68.3 [-79.4; -55.6], p 0.000 | +17.5 [+6.3; +28.6], p 0.007 | +4.8 [-9.5; +19.0], p 1.000 | — | -36.5 [-50.8; -22.2], p 0.000 | -79.4 [-88.9; -68.3], p 0.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -27.0 [-39.7; -14.3], p 0.001 | +36.5 [+22.2; +50.8], p 0.000 | -31.7 [-42.9; -20.6], p 0.000 | +50.8 [+38.1; +63.5], p 0.000 | +25.4 [+11.1; +39.7], p 0.007 | +27.0 [+14.3; +39.7], p 0.001 | — | -28.6 [-41.3; -15.9], p 0.000 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -19.0 [-31.7; -6.3], p 0.024 | +54.0 [+39.7; +66.7], p 0.000 | -14.3 [-23.8; -6.3], p 0.004 | +57.1 [+44.4; +69.8], p 0.000 | +33.3 [+17.5; +47.6], p 0.001 | +42.9 [+28.6; +57.1], p 0.000 | +20.6 [+7.9; +34.9], p 0.014 | — |
### top1: other forecasts' probabilities, problems without peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 56.1 (64.0) | 56.1 (45.7) | 43.9 (2.9) | 42.1 (3.1) | 49.1 (3.2) | 26.3 (2.9) | 43.9 (4.1) | 29.8 (1.7) |
| qwen3.7-flash · dellma, from llm | 38.6 (44.6) | 43.9 (64.0) | 36.8 (3.4) | 33.3 (3.7) | 29.8 (3.0) | 31.6 (2.5) | 42.1 (5.0) | 31.6 (1.8) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 50.9 (3.8) | 50.9 (4.5) | 56.1 (64.0) | 56.1 (4.4) | 52.6 (2.0) | 38.6 (1.8) | 52.6 (15.6) | 52.6 (9.6) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 66.7 (4.0) | 59.6 (4.1) | 68.4 (4.0) | 80.7 (64.0) | 57.9 (2.0) | 45.6 (1.7) | 70.2 (3.7) | 56.1 (2.3) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 52.6 (3.5) | 47.4 (3.8) | 43.9 (2.5) | 35.1 (2.6) | 84.2 (64.0) | 43.9 (1.7) | 50.9 (2.5) | 33.3 (1.7) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 15.8 (4.2) | 17.5 (3.3) | 31.6 (1.8) | 29.8 (1.9) | 28.1 (2.3) | 14.0 (64.0) | 31.6 (2.3) | 24.6 (1.0) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 54.4 (4.0) | 56.1 (4.7) | 47.4 (17.1) | 54.4 (3.6) | 35.1 (1.9) | 35.1 (1.8) | 50.9 (64.0) | 49.1 (9.9) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 31.6 (3.7) | 26.3 (4.4) | 36.8 (10.5) | 38.6 (2.7) | 19.3 (2.0) | 24.6 (1.8) | 33.3 (12.1) | 33.3 (64.0) |
### top1: other forecasts' probabilities, against the table sampled from the deciding forecast, problems without peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | — | +12.3 [+0.0; +24.6], p 0.461 | -12.3 [-29.8; +5.3], p 0.539 | -38.6 [-52.6; -24.6], p 0.000 | -35.1 [-49.1; -21.1], p 0.000 | +12.3 [+1.8; +22.8], p 0.131 | -7.0 [-22.8; +8.8], p 1.000 | -3.5 [-19.3; +12.3], p 1.000 |
| qwen3.7-flash · dellma, from llm | -17.5 [-33.3; -1.8], p 0.262 | — | -19.3 [-35.1; -3.5], p 0.133 | -47.4 [-61.4; -33.3], p 0.000 | -54.4 [-68.4; -38.6], p 0.000 | +17.5 [+3.5; +31.6], p 0.124 | -8.8 [-24.6; +7.0], p 1.000 | -1.8 [-19.3; +15.8], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -5.3 [-19.3; +8.8], p 1.000 | +7.0 [-7.0; +21.1], p 0.909 | — | -24.6 [-36.8; -14.0], p 0.000 | -31.6 [-43.9; -19.3], p 0.000 | +24.6 [+8.8; +40.4], p 0.033 | +1.8 [-7.0; +10.5], p 1.000 | +19.3 [+7.0; +31.6], p 0.044 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +10.5 [-7.0; +28.1], p 1.000 | +15.8 [+0.0; +31.6], p 0.461 | +12.3 [+0.0; +24.6], p 0.474 | — | -26.3 [-40.4; -12.3], p 0.001 | +31.6 [+17.5; +45.6], p 0.002 | +19.3 [+7.0; +31.6], p 0.044 | +22.8 [+10.5; +35.1], p 0.016 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -3.5 [-21.1; +14.0], p 1.000 | +3.5 [-12.3; +19.3], p 0.909 | -12.3 [-28.1; +3.5], p 0.539 | -45.6 [-59.6; -31.6], p 0.000 | — | +29.8 [+14.0; +43.9], p 0.005 | +0.0 [-17.5; +15.8], p 1.000 | +0.0 [-17.5; +15.8], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -40.4 [-54.4; -26.3], p 0.000 | -26.3 [-42.1; -8.8], p 0.041 | -24.6 [-42.1; -7.0], p 0.120 | -50.9 [-64.9; -36.8], p 0.000 | -56.1 [-70.2; -42.1], p 0.000 | — | -19.3 [-36.8; -1.8], p 0.307 | -8.8 [-26.3; +8.8], p 1.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -1.8 [-19.3; +14.0], p 1.000 | +12.3 [-1.8; +26.3], p 0.501 | -8.8 [-19.3; +1.8], p 0.539 | -26.3 [-38.6; -14.0], p 0.000 | -49.1 [-63.2; -35.1], p 0.000 | +21.1 [+7.0; +35.1], p 0.047 | — | +15.8 [+5.3; +28.1], p 0.112 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -24.6 [-38.6; -10.5], p 0.026 | -17.5 [-31.6; -3.5], p 0.248 | -19.3 [-33.3; -7.0], p 0.089 | -42.1 [-56.1; -28.1], p 0.000 | -64.9 [-77.2; -52.6], p 0.000 | +10.5 [-3.5; +24.6], p 0.238 | -17.5 [-28.1; -8.8], p 0.014 | — |
### top1: the same tables with only some of their situations carrying the decision, per action and seed, drawn at random; accuracy (mean over 200 draws) on the 120 problems every table has

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 39.4 | 43.8 | 50.6 | 58.5 | 66.4 |
| qwen3.7-flash · dellma, from llm | 30.7 | 31.9 | 32.2 | 32.2 | 33.6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 52.3 | 61.0 | 68.1 | 72.1 | 75.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 36.0 | 37.5 | 38.9 | 40.1 | 41.0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 35.1 | 38.0 | 41.7 | 46.0 | 48.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 26.8 | 25.3 | 21.5 | 18.9 | 14.8 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 37.0 | 42.0 | 47.7 | 53.2 | 56.1 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 41.1 | 48.8 | 56.6 | 62.5 | 65.5 |
### top1: fewer situations carrying the decision, problems with peach

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 40.5 | 47.1 | 57.0 | 68.5 | 79.2 |
| qwen3.7-flash · dellma, from llm | 27.4 | 28.5 | 27.7 | 26.9 | 27.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 59.5 | 72.7 | 84.1 | 91.0 | 95.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 17.9 | 13.3 | 9.5 | 7.1 | 6.0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 26.2 | 26.3 | 25.5 | 25.0 | 22.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 24.9 | 23.7 | 20.2 | 18.2 | 12.5 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 35.6 | 42.2 | 49.6 | 56.9 | 60.6 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 47.8 | 62.1 | 77.0 | 88.7 | 94.1 |
### top1: fewer situations carrying the decision, problems without peach

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 38.3 | 40.1 | 43.6 | 47.5 | 52.4 |
| qwen3.7-flash · dellma, from llm | 34.4 | 35.8 | 37.1 | 38.1 | 40.6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 44.3 | 48.0 | 50.4 | 51.3 | 52.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 56.0 | 64.2 | 71.4 | 76.6 | 79.6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 44.9 | 50.9 | 59.7 | 69.1 | 76.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 28.9 | 27.0 | 22.9 | 19.6 | 17.4 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 38.5 | 41.8 | 45.5 | 49.1 | 51.1 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 33.6 | 34.2 | 34.2 | 33.6 | 33.9 |
### top1: what the ranker was asked, per problem; the compared pairs by how many state variables their two situations differ in, %

| Table sampled from | Pairs compared | Differ in 0 | Differ in 1 | Differ in 2 | Differ in 3-4 | Differ in 5+ | Invalid rankings | Fit reproduces, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 4405 | 1.1 | 0.2 | 1.3 | 13.7 | 83.5 | 1083/3522 | 59.1 |
| qwen3.7-flash · dellma, from llm | 4644 | 1.1 | 0.3 | 1.5 | 14.7 | 82.4 | 296/1174 | 58.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 4407 | 2.6 | 6.9 | 15.3 | 42.3 | 33.0 | 1184/3522 | 58.7 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 4395 | 2.5 | 6.7 | 15.2 | 42.4 | 33.1 | 1190/3522 | 58.6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 4304 | 2.5 | 7.0 | 15.5 | 42.8 | 32.3 | 410/1174 | 58.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 4377 | 2.5 | 6.9 | 15.1 | 41.8 | 33.6 | 438/1174 | 58.3 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 4420 | 1.9 | 4.3 | 11.3 | 39.4 | 43.0 | 376/1174 | 58.8 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 4370 | 7.2 | 19.2 | 26.9 | 37.6 | 9.1 | 414/1174 | 59.2 |
### top1: a comparison made twice gives the same order again, % (repeated pairs per problem)

| Table sampled from | Different actions: repeated | same order, differ in 0 | same order, differ in 1 | same order, differ in 2 | same order, differ in 3-4 | same order, differ in 5+ | Same action: repeated | same order, differ in 0 | same order, differ in 1 | same order, differ in 2 | same order, differ in 3-4 | same order, differ in 5+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 163.9 | 61.0 | 62.0 | 56.5 | 60.7 | 61.5 | 60.5 | 80.0 | 73.2 | 71.2 | 70.9 | 69.9 |
| qwen3.7-flash · dellma, from llm | 179.0 | 57.2 | 60.9 | 63.2 | 62.2 | 59.9 | 64.1 | — | 65.7 | 75.4 | 66.2 | 64.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 163.5 | 64.3 | 66.0 | 65.1 | 63.5 | 61.5 | 60.3 | 86.7 | 70.4 | 70.9 | 70.2 | 69.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 162.1 | 62.7 | 66.3 | 64.7 | 63.5 | 61.5 | 60.1 | 86.3 | 72.9 | 70.0 | 69.3 | 69.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 157.5 | 59.8 | 60.8 | 60.0 | 59.2 | 59.3 | 57.9 | 78.3 | 72.6 | 68.3 | 69.2 | 66.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 161.6 | 58.0 | 58.3 | 58.8 | 56.9 | 57.3 | 59.3 | 86.7 | 71.4 | 70.6 | 70.8 | 69.4 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 164.3 | 64.7 | 68.8 | 66.5 | 63.5 | 61.3 | 60.3 | 83.5 | 69.6 | 72.2 | 69.3 | 68.7 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 161.2 | 66.8 | 64.6 | 62.7 | 61.7 | 57.6 | 59.0 | 90.3 | 70.0 | 70.9 | 70.0 | 71.6 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma rankings \
  runs/agriculture-2021/qwen3.7-flash/dellma-uniform runs/agriculture-2021/qwen3.7-flash/dellma-uniform+seed=1 runs/agriculture-2021/qwen3.7-flash/dellma-uniform+seed=2 runs/agriculture-2021/qwen3.7-flash/dellma runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting+seed=1 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting+seed=2 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle+seed=1 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle+seed=2 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-shuffled runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-shuffled-2 runs/agriculture-2021/qwen3.7-flash/clef-2/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.16/dellma-jev-forecasting --forecasts uniform,llm,jev,oracle,shuffled-1,shuffled-2,clef-2,jev-1.16 --jev jev-1.14 --kept 2,4,8,16,32 --variant top1 --split-by peach --markdown
```
