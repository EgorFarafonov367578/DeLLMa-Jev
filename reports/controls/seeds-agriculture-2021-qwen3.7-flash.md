### pairs: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 120 | 78.3 | 94.3 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | 120 | 75.8 | 93.5 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | 120 | 70.8 | 91.6 | <0.001 |
| qwen3.7-flash · dellma-uniform/pairs | 120 | 69.2 | 90.7 | <0.001 |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | 120 | 70.0 | 89.9 | <0.001 |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | 120 | 70.0 | 89.7 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 120 | 40.8 | 89.8 | 0.008 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 120 | 40.8 | 89.0 | 0.008 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 120 | 40.0 | 89.8 | 0.013 |
### pairs: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | 78.3 | 75.8 | +2.5 [-3.3; +8.3] | 0.581 | 1.000 | 8/5 | 88% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | 78.3 | 70.8 | +7.5 [+0.0; +15.0] | 0.078 | 1.000 | 15/6 | 81% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · dellma-uniform/pairs | 78.3 | 69.2 | +9.2 [+0.0; +18.3] | 0.080 | 1.000 | 22/11 | 68% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | 78.3 | 70.0 | +8.3 [+0.0; +16.7] | 0.087 | 1.000 | 19/9 | 71% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | 78.3 | 70.0 | +8.3 [+0.0; +17.5] | 0.099 | 1.000 | 20/10 | 69% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 78.3 | 40.8 | +37.5 [+25.8; +49.2] | 0.000 | 0.000 | 56/11 | 44% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 78.3 | 40.8 | +37.5 [+25.8; +48.3] | 0.000 | 0.000 | 55/10 | 46% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 78.3 | 40.0 | +38.3 [+25.8; +50.0] | 0.000 | 0.000 | 58/12 | 42% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | 75.8 | 70.8 | +5.0 [-1.7; +11.7] | 0.238 | 1.000 | 12/6 | 84% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · dellma-uniform/pairs | 75.8 | 69.2 | +6.7 [-1.7; +15.0] | 0.185 | 1.000 | 18/10 | 73% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | 75.8 | 70.0 | +5.8 [-3.3; +14.2] | 0.265 | 1.000 | 18/11 | 69% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | 75.8 | 70.0 | +5.8 [-3.3; +15.0] | 0.296 | 1.000 | 20/13 | 68% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 75.8 | 40.8 | +35.0 [+22.5; +46.7] | 0.000 | 0.000 | 56/14 | 42% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 75.8 | 40.8 | +35.0 [+23.3; +46.7] | 0.000 | 0.000 | 54/12 | 45% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 75.8 | 40.0 | +35.8 [+23.3; +47.5] | 0.000 | 0.000 | 56/13 | 42% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · dellma-uniform/pairs | 70.8 | 69.2 | +1.7 [-8.3; +11.7] | 0.868 | 1.000 | 19/17 | 65% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | 70.8 | 70.0 | +0.8 [-7.5; +9.2] | 1.000 | 1.000 | 14/13 | 69% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | 70.8 | 70.0 | +0.8 [-8.3; +10.8] | 1.000 | 1.000 | 18/17 | 65% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 70.8 | 40.8 | +30.0 [+17.5; +41.7] | 0.000 | 0.000 | 51/15 | 43% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 70.8 | 40.8 | +30.0 [+17.5; +42.5] | 0.000 | 0.000 | 52/16 | 42% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 70.8 | 40.0 | +30.8 [+18.3; +42.5] | 0.000 | 0.000 | 52/15 | 42% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | 69.2 | 70.0 | -0.8 [-10.8; +9.2] | 1.000 | 1.000 | 18/19 | 67% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | 69.2 | 70.0 | -0.8 [-11.7; +10.0] | 1.000 | 1.000 | 20/21 | 62% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 69.2 | 40.8 | +28.3 [+16.7; +39.2] | 0.000 | 0.000 | 46/12 | 47% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 69.2 | 40.8 | +28.3 [+16.7; +40.0] | 0.000 | 0.000 | 48/14 | 44% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 69.2 | 40.0 | +29.2 [+16.7; +40.8] | 0.000 | 0.000 | 49/14 | 42% |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | 70.0 | 70.0 | +0.0 [-9.2; +9.2] | 1.000 | 1.000 | 16/16 | 70% |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 70.0 | 40.8 | +29.2 [+16.7; +41.7] | 0.000 | 0.001 | 53/18 | 35% |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 70.0 | 40.8 | +29.2 [+16.7; +41.7] | 0.000 | 0.001 | 53/18 | 35% |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 70.0 | 40.0 | +30.0 [+17.5; +42.5] | 0.000 | 0.000 | 52/16 | 37% |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 70.0 | 40.8 | +29.2 [+16.7; +40.8] | 0.000 | 0.000 | 49/14 | 42% |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 70.0 | 40.8 | +29.2 [+17.5; +40.8] | 0.000 | 0.000 | 48/13 | 42% |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 70.0 | 40.0 | +30.0 [+17.5; +41.7] | 0.000 | 0.000 | 50/14 | 39% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 40.8 | 40.8 | +0.0 [-5.0; +5.0] | 1.000 | 1.000 | 5/5 | 86% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 40.8 | 40.0 | +0.8 [-5.0; +6.7] | 1.000 | 1.000 | 7/6 | 87% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 40.8 | 40.0 | +0.8 [-4.2; +5.8] | 1.000 | 1.000 | 5/4 | 84% |
### pairs: runs that differ by the seed only

| Run | Seeds | Accuracy: mean, SD | Accuracy: min to max |
| --- | --- | --- | --- |
| dellma-jev-forecasting/pairs | 0, 1, 2 | 75.0, SD 3.8 | 70.8 to 78.3 |
### pairs: runs that differ by the seed only

| Run | Seeds | Accuracy: mean, SD | Accuracy: min to max |
| --- | --- | --- | --- |
| dellma-uniform/pairs | 0, 1, 2 | 69.7, SD 0.5 | 69.2 to 70.0 |
### pairs: runs that differ by the seed only

| Run | Seeds | Accuracy: mean, SD | Accuracy: min to max |
| --- | --- | --- | --- |
| dellma-jev-oracle/pairs | 0, 1, 2 | 40.6, SD 0.5 | 40.0 to 40.8 |
### pairs: accuracy with peach and without

| Run | with peach | without peach |
| --- | --- | --- |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 93.7 (63) | 61.4 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | 92.1 (63) | 57.9 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | 87.3 (63) | 52.6 (57) |
| qwen3.7-flash · dellma-uniform/pairs | 76.2 (63) | 61.4 (57) |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | 84.1 (63) | 54.4 (57) |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | 81.0 (63) | 57.9 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 7.9 (63) | 77.2 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | 7.9 (63) | 77.2 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | 6.3 (63) | 77.2 (57) |
### pairs: paired differences with peach and without, A - B

| A | B | with peach: Difference [95% CI], pp | with peach: p | with peach: p (Holm) | without peach: Difference [95% CI], pp | without peach: p | without peach: p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | +1.6 [-4.8; +9.5] | 1.000 | 1.000 | +3.5 [-5.3; +14.0] | 0.727 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | +6.3 [-3.2; +15.9] | 0.344 | 1.000 | +8.8 [-1.8; +19.3] | 0.227 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · dellma-uniform/pairs | +17.5 [+6.3; +28.6] | 0.007 | 0.126 | +0.0 [-14.0; +14.0] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | +9.5 [-1.6; +20.6] | 0.180 | 1.000 | +7.0 [-5.3; +19.3] | 0.424 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | +12.7 [+1.6; +23.8] | 0.057 | 0.918 | +3.5 [-10.5; +17.5] | 0.804 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +85.7 [+76.2; +93.7] | 0.000 | 0.000 | -15.8 [-28.1; -3.5] | 0.022 | 0.517 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +85.7 [+76.2; +93.7] | 0.000 | 0.000 | -15.8 [-26.3; -5.3] | 0.012 | 0.316 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +87.3 [+79.4; +95.2] | 0.000 | 0.000 | -15.8 [-28.1; -3.5] | 0.035 | 0.773 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | +4.8 [-3.2; +12.7] | 0.453 | 1.000 | +5.3 [-5.3; +15.8] | 0.549 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · dellma-uniform/pairs | +15.9 [+6.3; +25.4] | 0.006 | 0.114 | -3.5 [-17.5; +10.5] | 0.804 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | +7.9 [-1.6; +17.5] | 0.227 | 1.000 | +3.5 [-10.5; +17.5] | 0.815 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | +11.1 [+0.0; +22.2] | 0.092 | 1.000 | +0.0 [-15.8; +15.8] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +84.1 [+74.6; +92.1] | 0.000 | 0.000 | -19.3 [-31.6; -7.0] | 0.013 | 0.331 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +84.1 [+74.6; +92.1] | 0.000 | 0.000 | -19.3 [-31.6; -8.8] | 0.003 | 0.113 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +85.7 [+76.2; +93.7] | 0.000 | 0.000 | -19.3 [-31.6; -7.0] | 0.007 | 0.223 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · dellma-uniform/pairs | +11.1 [+0.0; +22.2] | 0.118 | 1.000 | -8.8 [-24.6; +7.0] | 0.383 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | +3.2 [-6.3; +12.7] | 0.754 | 1.000 | -1.8 [-15.8; +12.3] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | +6.3 [-6.3; +19.0] | 0.481 | 1.000 | -5.3 [-19.3; +8.8] | 0.629 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +79.4 [+69.8; +88.9] | 0.000 | 0.000 | -24.6 [-36.8; -12.3] | 0.001 | 0.019 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +79.4 [+69.8; +88.9] | 0.000 | 0.000 | -24.6 [-36.9; -12.3] | 0.001 | 0.045 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +81.0 [+71.4; +90.5] | 0.000 | 0.000 | -24.6 [-36.8; -12.3] | 0.001 | 0.019 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma-uniform+seed=1/pairs | -7.9 [-20.6; +3.2] | 0.302 | 1.000 | +7.0 [-8.8; +22.8] | 0.523 | 1.000 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | -4.8 [-19.0; +9.5] | 0.664 | 1.000 | +3.5 [-12.3; +19.3] | 0.824 | 1.000 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +68.3 [+57.1; +79.4] | 0.000 | 0.000 | -15.8 [-28.1; -3.5] | 0.035 | 0.773 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +68.3 [+55.6; +79.4] | 0.000 | 0.000 | -15.8 [-29.8; -1.8] | 0.049 | 0.981 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +69.8 [+58.7; +81.0] | 0.000 | 0.000 | -15.8 [-29.8; -1.8] | 0.064 | 1.000 |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · dellma-uniform+seed=2/pairs | +3.2 [-9.5; +15.9] | 0.815 | 1.000 | -3.5 [-15.8; +8.8] | 0.791 | 1.000 |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +76.2 [+65.1; +85.7] | 0.000 | 0.000 | -22.8 [-38.6; -7.0] | 0.011 | 0.297 |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +76.2 [+63.5; +87.3] | 0.000 | 0.000 | -22.8 [-36.8; -8.8] | 0.007 | 0.223 |
| qwen3.7-flash · dellma-uniform+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +77.8 [+66.7; +87.3] | 0.000 | 0.000 | -22.8 [-36.8; -8.8] | 0.004 | 0.142 |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +73.0 [+61.9; +84.1] | 0.000 | 0.000 | -19.3 [-33.3; -5.3] | 0.013 | 0.331 |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +73.0 [+61.9; +84.1] | 0.000 | 0.000 | -19.3 [-31.6; -7.0] | 0.007 | 0.223 |
| qwen3.7-flash · dellma-uniform+seed=2/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +74.6 [+63.5; +85.7] | 0.000 | 0.000 | -19.3 [-33.3; -5.3] | 0.013 | 0.331 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | +0.0 [-6.3; +6.3] | 1.000 | 1.000 | +0.0 [-8.8; +8.8] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +1.6 [-3.2; +7.9] | 1.000 | 1.000 | +0.0 [-10.5; +10.5] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=1/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle+seed=2/pairs | +1.6 [+0.0; +4.8] | 1.000 | 1.000 | +0.0 [-10.5; +10.5] | 1.000 | 1.000 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma compare \
  runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting+seed=1 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting+seed=2 runs/agriculture-2021/qwen3.7-flash/dellma-uniform runs/agriculture-2021/qwen3.7-flash/dellma-uniform+seed=1 runs/agriculture-2021/qwen3.7-flash/dellma-uniform+seed=2 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle+seed=1 runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle+seed=2 --variant pairs --split-by peach --markdown
```
