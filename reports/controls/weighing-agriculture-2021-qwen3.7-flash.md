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
### pairs: the same tables run again with another seed; problems right in k of the seeds

| Table sampled from | Seeds | Same action in every seed, % | Right in 0 | Right in 1 | Right in 2 | Right in 3 |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 0, 1, 2 | 50.0 | 11 | 21 | 34 | 54 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 0, 1, 2 | 76.7 | 18 | 10 | 16 | 76 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 0, 1, 2 | 78.3 | 64 | 6 | 10 | 40 |
### pairs: the same tables, their situations weighed differently; accuracy on the 120 problems every table has

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 75.8 | 75.8 | 75.8 | 75.8 |
| qwen3.7-flash · dellma, from llm | 40.0 | 43.3 | 40.0 | 43.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 77.5 | 78.3 | 75.8 | 79.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 41.7 | 42.5 | 45.0 | 42.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 55.8 | 57.5 | 54.2 | 53.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 18.3 | 18.3 | 20.8 | 18.3 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 62.5 | 65.8 | 60.0 | 65.8 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 67.5 | 63.3 | 63.3 | 64.2 |
### pairs: the tables as runs, seeds pooled, against each other; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · dellma, from llm | +32.5 [+22.5; +42.5], p 0.000 | 45/6 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -2.5 [-10.8; +5.8], p 1.000 | 11/14 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +33.3 [+20.8; +45.8], p 0.000 | 56/16 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +18.3 [+7.5; +29.2], p 0.027 | 35/13 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +57.5 [+46.7; +67.5], p 0.000 | 75/6 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +10.0 [+0.0; +20.0], p 0.391 | 24/12 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +12.5 [+3.3; +22.5], p 0.141 | 26/11 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -35.0 [-45.0; -24.2], p 0.000 | 7/49 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +0.8 [-9.2; +10.8], p 1.000 | 20/19 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -14.2 [-25.0; -3.3], p 0.129 | 14/31 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +25.0 [+12.5; +36.7], p 0.002 | 45/15 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -22.5 [-33.3; -11.7], p 0.002 | 11/38 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -20.0 [-32.5; -7.5], p 0.038 | 19/43 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +35.8 [+24.2; +47.5], p 0.000 | 55/12 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +20.8 [+10.0; +31.7], p 0.009 | 38/13 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +60.0 [+49.2; +70.0], p 0.000 | 79/7 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +12.5 [+4.2; +20.8], p 0.065 | 21/6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +15.0 [+7.5; +23.3], p 0.008 | 22/4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -15.0 [-25.0; -5.0], p 0.065 | 11/29 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +24.2 [+11.7; +35.8], p 0.004 | 45/16 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -23.3 [-34.2; -12.5], p 0.002 | 12/40 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -20.8 [-34.2; -6.7], p 0.065 | 26/51 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +39.2 [+26.7; +50.8], p 0.000 | 60/13 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -8.3 [-17.5; +0.8], p 0.607 | 12/22 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -5.8 [-18.3; +6.7], p 1.000 | 25/32 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -47.5 [-59.2; -35.0], p 0.000 | 12/69 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -45.0 [-56.7; -33.3], p 0.000 | 11/65 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +2.5 [-6.7; +11.7], p 1.000 | 17/14 |
### pairs: paired differences against the run itself, pp [95% CI]; exact test, Holm within a row

| Table sampled from | Sharper: squared - run | Flatter: square root - run | Every situation equal - run |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | +0.0 [+0.0; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 | +0.0 [+0.0; +0.0], p 1.000 |
| qwen3.7-flash · dellma, from llm | -3.3 [-9.2; +2.5], p 0.775 | -3.3 [-6.7; -0.8], p 0.375 | +0.0 [+0.0; +0.0], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -0.8 [-5.0; +3.3], p 1.000 | -2.5 [-7.5; +2.5], p 1.000 | +0.8 [+0.0; +2.5], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -0.8 [-4.2; +1.7], p 1.000 | +2.5 [+0.0; +5.8], p 0.750 | +0.0 [+0.0; +0.0], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -1.7 [-7.5; +4.2], p 0.909 | -3.3 [-10.0; +3.3], p 0.909 | -4.2 [-8.3; -0.8], p 0.188 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +0.0 [-5.8; +5.8], p 1.000 | +2.5 [-2.5; +8.3], p 1.000 | +0.0 [-2.5; +2.5], p 1.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -3.3 [-8.3; +1.7], p 0.688 | -5.8 [-12.5; +0.0], p 0.355 | +0.0 [-2.5; +2.5], p 1.000 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +4.2 [+0.0; +8.3], p 0.375 | +0.0 [-5.8; +5.8], p 1.000 | +0.8 [-2.5; +4.2], p 1.000 |
### pairs: situations weighed differently, problems with peach

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 90.5 | 90.5 | 90.5 | 90.5 |
| qwen3.7-flash · dellma, from llm | 34.9 | 36.5 | 34.9 | 36.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 95.2 | 95.2 | 92.1 | 95.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 4.8 | 7.9 | 11.1 | 7.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 44.4 | 46.0 | 42.9 | 42.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 14.3 | 17.5 | 20.6 | 19.0 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 69.8 | 71.4 | 61.9 | 71.4 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 95.2 | 88.9 | 81.0 | 87.3 |
### pairs: the tables as runs, seeds pooled, against each other, problems with peach; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · dellma, from llm | +54.0 [+41.3; +66.7], p 0.000 | 35/1 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -4.8 [-14.3; +4.8], p 1.000 | 3/6 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +82.5 [+71.4; +92.1], p 0.000 | 53/1 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +44.4 [+30.2; +58.7], p 0.000 | 31/3 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +73.0 [+60.3; +84.1], p 0.000 | 47/1 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +19.0 [+6.3; +31.7], p 0.095 | 16/4 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +1.6 [-7.9; +12.7], p 1.000 | 6/5 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -58.7 [-71.4; -46.0], p 0.000 | 1/38 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +28.6 [+15.9; +41.3], p 0.002 | 20/2 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -9.5 [-23.8; +4.8], p 1.000 | 9/15 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +19.0 [+3.2; +34.9], p 0.214 | 20/8 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -34.9 [-50.8; -19.0], p 0.002 | 6/28 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -52.4 [-66.7; -36.5], p 0.000 | 4/37 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +87.3 [+79.4; +95.2], p 0.000 | 55/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +49.2 [+36.5; +61.9], p 0.000 | 31/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +77.8 [+66.7; +87.3], p 0.000 | 49/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +23.8 [+12.7; +34.9], p 0.003 | 16/1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +6.3 [-1.6; +15.9], p 1.000 | 6/2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -38.1 [-50.8; -25.4], p 0.000 | 1/25 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -9.5 [-22.2; +3.2], p 1.000 | 5/11 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -63.5 [-74.6; -50.8], p 0.000 | 0/40 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -81.0 [-90.5; -71.4], p 0.000 | 0/51 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +28.6 [+14.3; +42.9], p 0.008 | 23/5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -25.4 [-38.1; -12.7], p 0.004 | 2/18 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -42.9 [-57.1; -28.6], p 0.000 | 3/30 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -54.0 [-68.3; -39.7], p 0.000 | 2/36 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -71.4 [-82.5; -58.7], p 0.000 | 1/46 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -17.5 [-30.2; -6.3], p 0.095 | 3/14 |
### pairs: situations weighed differently, problems without peach

| Table sampled from | Sharper: squared | The run | Flatter: square root | Every situation equal |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 59.6 | 59.6 | 59.6 | 59.6 |
| qwen3.7-flash · dellma, from llm | 45.6 | 50.9 | 45.6 | 50.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 57.9 | 59.6 | 57.9 | 61.4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 82.5 | 80.7 | 82.5 | 80.7 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 68.4 | 70.2 | 66.7 | 64.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 22.8 | 19.3 | 21.1 | 17.5 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 54.4 | 59.6 | 57.9 | 59.6 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 36.8 | 35.1 | 43.9 | 38.6 |
### pairs: the tables as runs, seeds pooled, against each other, problems without peach; A - B, pp [95% CI]; exact test, Holm over the table

| A | B | Difference | Only A / only B right |
| --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · dellma, from llm | +8.8 [-3.5; +21.1], p 1.000 | 10/5 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | +0.0 [-14.0; +14.0], p 1.000 | 8/8 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -21.1 [-35.1; -7.0], p 0.113 | 3/15 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -10.5 [-22.8; +1.8], p 1.000 | 4/10 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +40.4 [+22.8; +56.1], p 0.002 | 28/5 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +0.0 [-14.0; +14.0], p 1.000 | 8/8 |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +24.6 [+8.8; +40.4], p 0.131 | 20/6 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -8.8 [-22.8; +5.3], p 1.000 | 6/11 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -29.8 [-42.1; -17.5], p 0.000 | 0/17 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -19.3 [-33.3; -5.3], p 0.346 | 5/16 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +31.6 [+14.0; +49.1], p 0.034 | 25/7 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -8.8 [-21.1; +3.5], p 1.000 | 5/10 |
| qwen3.7-flash · dellma, from llm | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +15.8 [+0.0; +31.6], p 0.940 | 15/6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -21.1 [-31.6; -10.5], p 0.010 | 0/12 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -10.5 [-26.3; +5.3], p 1.000 | 7/13 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +40.4 [+21.1; +57.9], p 0.004 | 30/7 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +0.0 [-10.5; +10.5], p 1.000 | 5/5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +24.6 [+12.3; +36.8], p 0.022 | 16/2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | +10.5 [-1.8; +22.8], p 1.000 | 10/4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +61.4 [+43.9; +77.2], p 0.000 | 40/5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +21.1 [+10.5; +31.6], p 0.010 | 12/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +45.6 [+33.3; +57.9], p 0.000 | 26/0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | +50.9 [+31.6; +68.4], p 0.000 | 37/8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | +10.5 [-1.8; +22.8], p 1.000 | 10/4 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +35.1 [+21.1; +49.1], p 0.001 | 22/2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -40.4 [-59.6; -19.3], p 0.011 | 10/33 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -15.8 [-33.3; +1.8], p 1.000 | 10/19 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | +24.6 [+14.0; +36.8], p 0.003 | 14/0 |
### pairs: another forecast's probabilities on the same tables; accuracy (effective sample size) on the 120 problems every table has

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 75.8 (64.0) | 74.2 (45.7) | 59.2 (2.9) | 52.5 (3.1) | 56.7 (3.2) | 44.2 (2.9) | 56.7 (4.1) | 53.3 (1.7) |
| qwen3.7-flash · dellma, from llm | 39.2 (44.6) | 43.3 (64.0) | 40.0 (3.4) | 35.0 (3.7) | 42.5 (3.0) | 43.3 (2.5) | 38.3 (5.0) | 37.5 (1.8) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 70.8 (3.8) | 70.8 (4.5) | 78.3 (64.0) | 65.0 (4.4) | 70.8 (2.0) | 70.8 (1.8) | 78.3 (15.6) | 75.0 (9.6) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 43.3 (4.0) | 40.0 (4.1) | 41.7 (4.0) | 42.5 (64.0) | 41.7 (2.0) | 36.7 (1.7) | 39.2 (3.7) | 49.2 (2.3) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 48.3 (3.5) | 47.5 (3.8) | 41.7 (2.5) | 48.3 (2.6) | 57.5 (64.0) | 35.8 (1.7) | 45.0 (2.5) | 43.3 (1.7) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 21.7 (4.2) | 22.5 (3.3) | 22.5 (1.8) | 27.5 (1.9) | 26.7 (2.3) | 18.3 (64.0) | 24.2 (2.3) | 20.8 (1.0) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 55.0 (4.0) | 58.3 (4.7) | 60.8 (17.1) | 58.3 (3.6) | 50.8 (1.9) | 49.2 (1.8) | 65.8 (64.0) | 60.8 (9.9) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 53.3 (3.7) | 54.2 (4.4) | 65.0 (10.5) | 55.8 (2.7) | 55.8 (2.0) | 52.5 (1.8) | 60.0 (12.1) | 63.3 (64.0) |
### pairs: another forecast's probabilities on the same tables, against the table sampled from the deciding forecast; pp [95% CI]; exact test, Holm within a column

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | — | +30.8 [+20.0; +40.8], p 0.000 | -19.2 [-30.0; -8.3], p 0.002 | +10.0 [-2.5; +22.5], p 0.444 | -0.8 [-11.7; +10.0], p 1.000 | +25.8 [+15.0; +36.7], p 0.000 | -9.2 [-19.2; +0.8], p 0.216 | -10.0 [-20.0; +0.0], p 0.161 |
| qwen3.7-flash · dellma, from llm | -36.7 [-46.7; -26.7], p 0.000 | — | -38.3 [-48.3; -28.3], p 0.000 | -7.5 [-17.5; +2.5], p 0.444 | -15.0 [-25.8; -4.2], p 0.077 | +25.0 [+14.2; +35.8], p 0.000 | -27.5 [-37.5; -17.5], p 0.000 | -25.8 [-37.5; -13.3], p 0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -5.0 [-14.2; +3.3], p 0.362 | +27.5 [+16.7; +38.3], p 0.000 | — | +22.5 [+11.7; +33.3], p 0.002 | +13.3 [+1.7; +24.2], p 0.131 | +52.5 [+40.8; +63.3], p 0.000 | +12.5 [+4.2; +20.8], p 0.024 | +11.7 [+4.2; +19.2], p 0.026 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -32.5 [-44.2; -20.0], p 0.000 | -3.3 [-13.3; +6.7], p 1.000 | -36.7 [-47.5; -25.0], p 0.000 | — | -15.8 [-25.8; -5.8], p 0.026 | +18.3 [+6.7; +30.0], p 0.005 | -26.7 [-37.5; -15.8], p 0.000 | -14.2 [-27.5; -0.8], p 0.160 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -27.5 [-39.2; -15.8], p 0.000 | +4.2 [-6.7; +15.0], p 1.000 | -36.7 [-46.7; -26.7], p 0.000 | +5.8 [-5.0; +16.7], p 0.444 | — | +17.5 [+6.7; +27.5], p 0.005 | -20.8 [-31.7; -10.0], p 0.002 | -20.0 [-30.8; -8.3], p 0.006 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -54.2 [-64.2; -44.2], p 0.000 | -20.8 [-31.7; -10.0], p 0.002 | -55.8 [-65.8; -45.0], p 0.000 | -15.0 [-27.5; -2.5], p 0.137 | -30.8 [-42.5; -18.3], p 0.000 | — | -41.7 [-53.3; -30.0], p 0.000 | -42.5 [-54.2; -30.8], p 0.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -20.8 [-31.7; -10.8], p 0.000 | +15.0 [+4.2; +25.8], p 0.053 | -17.5 [-25.8; -9.2], p 0.001 | +15.8 [+5.8; +25.8], p 0.020 | -6.7 [-16.7; +3.3], p 0.768 | +30.8 [+20.0; +41.7], p 0.000 | — | -2.5 [-11.7; +6.7], p 0.728 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -22.5 [-32.5; -12.5], p 0.000 | +10.8 [-0.8; +22.5], p 0.314 | -13.3 [-20.8; -5.8], p 0.002 | +13.3 [+0.8; +25.8], p 0.208 | -1.7 [-13.3; +10.0], p 1.000 | +34.2 [+23.3; +45.0], p 0.000 | -5.8 [-14.2; +2.5], p 0.265 | — |
### pairs: other forecasts' probabilities, problems with peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 90.5 (64.0) | 88.9 (45.7) | 68.3 (2.9) | 57.1 (3.1) | 58.7 (3.2) | 50.8 (2.9) | 65.1 (4.1) | 65.1 (1.7) |
| qwen3.7-flash · dellma, from llm | 34.9 (44.6) | 36.5 (64.0) | 38.1 (3.4) | 28.6 (3.7) | 33.3 (3.0) | 47.6 (2.5) | 36.5 (5.0) | 31.7 (1.8) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 87.3 (3.8) | 84.1 (4.5) | 95.2 (64.0) | 69.8 (4.4) | 76.2 (2.0) | 84.1 (1.8) | 93.7 (15.6) | 93.7 (9.6) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 15.9 (4.0) | 12.7 (4.1) | 9.5 (4.0) | 7.9 (64.0) | 15.9 (2.0) | 9.5 (1.7) | 9.5 (3.7) | 22.2 (2.3) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 42.9 (3.5) | 41.3 (3.8) | 42.9 (2.5) | 46.0 (2.6) | 46.0 (64.0) | 33.3 (1.7) | 39.7 (2.5) | 42.9 (1.7) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 23.8 (4.2) | 20.6 (3.3) | 25.4 (1.8) | 27.0 (1.9) | 28.6 (2.3) | 17.5 (64.0) | 27.0 (2.3) | 20.6 (1.0) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 55.6 (4.0) | 57.1 (4.7) | 66.7 (17.1) | 52.4 (3.6) | 52.4 (1.9) | 46.0 (1.8) | 71.4 (64.0) | 68.3 (9.9) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 68.3 (3.7) | 71.4 (4.4) | 82.5 (10.5) | 68.3 (2.7) | 69.8 (2.0) | 61.9 (1.8) | 74.6 (12.1) | 88.9 (64.0) |
### pairs: other forecasts' probabilities, against the table sampled from the deciding forecast, problems with peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | — | +52.4 [+38.1; +65.1], p 0.000 | -27.0 [-39.7; -14.3], p 0.000 | +49.2 [+36.5; +61.9], p 0.000 | +12.7 [-3.2; +28.6], p 0.506 | +33.3 [+17.5; +49.2], p 0.001 | -6.3 [-20.6; +7.9], p 1.000 | -23.8 [-36.5; -11.1], p 0.002 |
| qwen3.7-flash · dellma, from llm | -55.6 [-68.3; -42.9], p 0.000 | — | -57.1 [-69.8; -44.4], p 0.000 | +20.6 [+9.5; +33.3], p 0.005 | -12.7 [-28.6; +3.2], p 0.506 | +30.2 [+15.9; +46.0], p 0.002 | -34.9 [-49.2; -20.6], p 0.000 | -57.1 [-69.8; -42.9], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -3.2 [-14.3; +7.9], p 0.791 | +47.6 [+31.7; +61.9], p 0.000 | — | +61.9 [+49.2; +73.0], p 0.000 | +30.2 [+14.3; +46.0], p 0.008 | +66.7 [+52.4; +79.4], p 0.000 | +22.2 [+11.1; +34.9], p 0.004 | +4.8 [-3.2; +12.7], p 0.453 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | -74.6 [-85.7; -61.9], p 0.000 | -23.8 [-36.5; -11.1], p 0.006 | -85.7 [-93.7; -76.2], p 0.000 | — | -30.2 [-42.9; -19.0], p 0.000 | -7.9 [-20.6; +4.8], p 0.302 | -61.9 [-73.0; -49.2], p 0.000 | -66.7 [-77.8; -54.0], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -47.6 [-60.3; -33.3], p 0.000 | +4.8 [-9.5; +19.0], p 0.678 | -52.4 [-65.1; -39.7], p 0.000 | +38.1 [+25.4; +50.8], p 0.000 | — | +15.9 [+3.2; +28.6], p 0.062 | -31.7 [-46.0; -15.9], p 0.001 | -46.0 [-58.7; -33.3], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -66.7 [-79.4; -54.0], p 0.000 | -15.9 [-30.2; -1.6], p 0.105 | -69.8 [-81.0; -57.1], p 0.000 | +19.0 [+4.8; +33.3], p 0.017 | -17.5 [-31.7; -3.2], p 0.173 | — | -44.4 [-58.7; -30.2], p 0.000 | -68.3 [-81.0; -54.0], p 0.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -34.9 [-49.2; -20.6], p 0.000 | +20.6 [+3.2; +38.1], p 0.105 | -28.6 [-41.3; -17.5], p 0.000 | +44.4 [+31.7; +57.1], p 0.000 | +6.3 [-7.9; +20.6], p 0.506 | +28.6 [+14.3; +42.9], p 0.002 | — | -20.6 [-33.3; -7.9], p 0.014 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -22.2 [-34.9; -9.5], p 0.005 | +34.9 [+19.0; +50.8], p 0.001 | -12.7 [-23.8; -3.2], p 0.039 | +60.3 [+47.6; +71.4], p 0.000 | +23.8 [+7.9; +39.7], p 0.041 | +44.4 [+30.2; +58.7], p 0.000 | +3.2 [-11.1; +17.5], p 1.000 | — |
### pairs: other forecasts' probabilities, problems without peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 59.6 (64.0) | 57.9 (45.7) | 49.1 (2.9) | 47.4 (3.1) | 54.4 (3.2) | 36.8 (2.9) | 47.4 (4.1) | 40.4 (1.7) |
| qwen3.7-flash · dellma, from llm | 43.9 (44.6) | 50.9 (64.0) | 42.1 (3.4) | 42.1 (3.7) | 52.6 (3.0) | 38.6 (2.5) | 40.4 (5.0) | 43.9 (1.8) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 52.6 (3.8) | 56.1 (4.5) | 59.6 (64.0) | 59.6 (4.4) | 64.9 (2.0) | 56.1 (1.8) | 61.4 (15.6) | 54.4 (9.6) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 73.7 (4.0) | 70.2 (4.1) | 77.2 (4.0) | 80.7 (64.0) | 70.2 (2.0) | 66.7 (1.7) | 71.9 (3.7) | 78.9 (2.3) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 54.4 (3.5) | 54.4 (3.8) | 40.4 (2.5) | 50.9 (2.6) | 70.2 (64.0) | 38.6 (1.7) | 50.9 (2.5) | 43.9 (1.7) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 19.3 (4.2) | 24.6 (3.3) | 19.3 (1.8) | 28.1 (1.9) | 24.6 (2.3) | 19.3 (64.0) | 21.1 (2.3) | 21.1 (1.0) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 54.4 (4.0) | 59.6 (4.7) | 54.4 (17.1) | 64.9 (3.6) | 49.1 (1.9) | 52.6 (1.8) | 59.6 (64.0) | 52.6 (9.9) |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 36.8 (3.7) | 35.1 (4.4) | 45.6 (10.5) | 42.1 (2.7) | 40.4 (2.0) | 42.1 (1.8) | 43.9 (12.1) | 35.1 (64.0) |
### pairs: other forecasts' probabilities, against the table sampled from the deciding forecast, problems without peach

| Table sampled from | Decided with uniform | Decided with llm | Decided with jev | Decided with oracle | Decided with shuffled-1 | Decided with shuffled-2 | Decided with clef-2 | Decided with jev-1.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | — | +7.0 [-7.0; +21.1], p 1.000 | -10.5 [-28.1; +7.0], p 0.654 | -33.3 [-47.4; -19.3], p 0.001 | -15.8 [-28.1; -3.5], p 0.141 | +17.5 [+1.8; +33.3], p 0.104 | -12.3 [-26.3; +1.8], p 0.501 | +5.3 [-10.5; +21.1], p 1.000 |
| qwen3.7-flash · dellma, from llm | -15.8 [-29.8; -1.8], p 0.318 | — | -17.5 [-31.6; -3.5], p 0.154 | -38.6 [-50.9; -26.3], p 0.000 | -17.5 [-33.3; -1.8], p 0.157 | +19.3 [+3.5; +35.1], p 0.104 | -19.3 [-33.3; -5.3], p 0.096 | +8.8 [-7.0; +24.6], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | -7.0 [-21.1; +7.0], p 1.000 | +5.3 [-8.8; +19.3], p 1.000 | — | -21.1 [-33.3; -10.5], p 0.004 | -5.3 [-19.3; +8.8], p 1.000 | +36.8 [+19.3; +54.4], p 0.003 | +1.8 [-8.8; +14.0], p 1.000 | +19.3 [+7.0; +33.3], p 0.064 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | +14.0 [+0.0; +28.1], p 0.385 | +19.3 [+5.3; +33.3], p 0.115 | +17.5 [+7.0; +28.1], p 0.038 | — | +0.0 [-15.8; +15.8], p 1.000 | +47.4 [+29.8; +64.9], p 0.000 | +12.3 [+1.8; +22.8], p 0.262 | +43.9 [+29.8; +57.9], p 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | -5.3 [-21.1; +10.5], p 1.000 | +3.5 [-12.3; +19.3], p 1.000 | -19.3 [-33.3; -5.3], p 0.096 | -29.8 [-43.9; -15.8], p 0.001 | — | +19.3 [+1.8; +36.8], p 0.104 | -8.8 [-24.6; +7.0], p 0.767 | +8.8 [-7.0; +24.6], p 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | -40.4 [-54.4; -26.3], p 0.000 | -26.3 [-42.1; -10.5], p 0.041 | -40.4 [-56.1; -22.8], p 0.000 | -52.6 [-68.4; -36.8], p 0.000 | -45.6 [-63.2; -26.3], p 0.000 | — | -38.6 [-57.9; -19.3], p 0.005 | -14.0 [-31.6; +3.5], p 0.740 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | -5.3 [-19.3; +8.8], p 1.000 | +8.8 [-3.5; +21.1], p 1.000 | -5.3 [-15.8; +5.3], p 0.654 | -15.8 [-26.3; -5.3], p 0.012 | -21.1 [-35.1; -7.0], p 0.038 | +33.3 [+15.8; +50.9], p 0.004 | — | +17.5 [+7.0; +29.8], p 0.038 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | -22.8 [-38.6; -7.0], p 0.088 | -15.8 [-31.6; -1.7], p 0.392 | -14.0 [-26.3; -3.5], p 0.154 | -38.6 [-50.9; -26.3], p 0.000 | -29.8 [-43.9; -15.8], p 0.003 | +22.8 [+7.0; +38.6], p 0.042 | -15.8 [-26.3; -7.0], p 0.023 | — |
### pairs: the same tables with only some of their situations carrying the decision, per action and seed, drawn at random; accuracy (mean over 200 draws) on the 120 problems every table has

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 50.3 | 56.6 | 62.7 | 68.9 | 72.5 |
| qwen3.7-flash · dellma, from llm | 35.4 | 37.1 | 38.9 | 39.8 | 40.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 66.7 | 71.1 | 74.3 | 76.6 | 77.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 40.2 | 40.6 | 41.4 | 41.8 | 42.1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 46.2 | 48.6 | 51.1 | 52.4 | 53.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 22.3 | 21.2 | 19.4 | 18.2 | 17.2 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 52.0 | 56.0 | 59.8 | 62.1 | 64.4 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 54.9 | 59.7 | 63.3 | 65.2 | 64.9 |
### pairs: fewer situations carrying the decision, problems with peach

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 54.2 | 63.5 | 71.5 | 80.7 | 86.4 |
| qwen3.7-flash · dellma, from llm | 31.7 | 33.4 | 34.5 | 34.6 | 35.1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 76.7 | 83.3 | 88.9 | 92.5 | 94.6 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 12.6 | 9.9 | 8.2 | 7.3 | 7.1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 38.8 | 39.6 | 40.5 | 40.8 | 40.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 21.7 | 21.2 | 18.5 | 16.7 | 15.5 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 53.8 | 58.4 | 63.5 | 66.0 | 68.8 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 68.7 | 77.4 | 84.0 | 88.4 | 89.7 |
### pairs: fewer situations carrying the decision, problems without peach

| Table sampled from | 2 per action | 4 per action | 8 per action | 16 per action | 32 per action |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 46.0 | 49.1 | 52.9 | 55.9 | 57.3 |
| qwen3.7-flash · dellma, from llm | 39.4 | 41.2 | 43.8 | 45.6 | 47.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 55.7 | 57.6 | 58.2 | 59.0 | 59.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 70.8 | 74.4 | 78.1 | 80.0 | 80.9 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 54.4 | 58.6 | 62.8 | 65.3 | 67.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 23.0 | 21.2 | 20.3 | 19.9 | 19.1 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 50.1 | 53.2 | 55.6 | 57.8 | 59.5 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 39.5 | 40.1 | 40.3 | 39.6 | 37.4 |
### pairs: what the ranker was asked, per problem; the compared pairs by how many state variables their two situations differ in, %

| Table sampled from | Pairs compared | Differ in 0 | Differ in 1 | Differ in 2 | Differ in 3-4 | Differ in 5+ | Invalid rankings | Fit reproduces, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma-uniform (seeds 0, 1, 2), from uniform | 4405 | 1.1 | 0.2 | 1.3 | 13.7 | 83.5 | 1083/3522 | 91.1 |
| qwen3.7-flash · dellma, from llm | 4644 | 1.1 | 0.3 | 1.5 | 14.7 | 82.4 | 296/1174 | 90.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting (seeds 0, 1, 2), from jev | 4407 | 2.6 | 6.9 | 15.3 | 42.3 | 33.0 | 1184/3522 | 91.5 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle (seeds 0, 1, 2), from oracle | 4395 | 2.5 | 6.7 | 15.2 | 42.4 | 33.1 | 1190/3522 | 91.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled, from shuffled-1 | 4304 | 2.5 | 7.0 | 15.5 | 42.8 | 32.3 | 410/1174 | 91.1 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2, from shuffled-2 | 4377 | 2.5 | 6.9 | 15.1 | 41.8 | 33.6 | 438/1174 | 90.3 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting, from jev | 4420 | 1.9 | 4.3 | 11.3 | 39.4 | 43.0 | 376/1174 | 91.2 |
| qwen3.7-flash · jev-1.16 · dellma-jev-forecasting, from jev | 4370 | 7.2 | 19.2 | 26.9 | 37.6 | 9.1 | 414/1174 | 91.3 |
### pairs: a comparison made twice gives the same order again, % (repeated pairs per problem)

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
  runs/agriculture-2021/qwen3.7-flash/dellma-uniform runs/agriculture-2021/qwen3.7-flash/dellma-uniform+seed=1 runs/agriculture-2021/qwen3.7-flash/dellma-uniform+seed=2 runs/agriculture-2021/qwen3.7-flash/dellma runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting+seed=1 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting+seed=2 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle+seed=1 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle+seed=2 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-shuffled runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-shuffled-2 runs/agriculture-2021/qwen3.7-flash/clef-2/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.16/dellma-jev-forecasting --forecasts uniform,llm,jev,oracle,shuffled-1,shuffled-2,clef-2,jev-1.16 --jev jev-1.14 --kept 2,4,8,16,32 --variant pairs --split-by peach --markdown
```
