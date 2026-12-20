### pairs: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/pairs | 120 | 43.3 | 78.5 | 0.001 |
| qwen3.7-flash · dellma-uniform/pairs | 120 | 69.2 | 90.7 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 120 | 78.3 | 94.3 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 120 | 40.8 | 89.8 | 0.008 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 120 | 57.5 | 90.5 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 120 | 18.3 | 70.4 | 0.999 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 120 | 65.8 | 91.9 | <0.001 |
### pairs: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · dellma-uniform/pairs | 43.3 | 69.2 | -25.8 [-35.8; -15.0] | 0.000 | 0.000 | 9/40 | 56% |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 43.3 | 78.3 | -35.0 [-44.2; -25.8] | 0.000 | 0.000 | 3/45 | 52% |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 43.3 | 40.8 | +2.5 [-6.7; +11.7] | 0.728 | 1.000 | 18/15 | 52% |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 43.3 | 57.5 | -14.2 [-25.0; -3.3] | 0.016 | 0.097 | 14/31 | 50% |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 43.3 | 18.3 | +25.0 [+12.5; +36.7] | 0.000 | 0.002 | 45/15 | 25% |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 43.3 | 65.8 | -22.5 [-33.3; -11.7] | 0.000 | 0.002 | 11/38 | 52% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 69.2 | 78.3 | -9.2 [-18.3; +0.0] | 0.080 | 0.321 | 11/22 | 68% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 69.2 | 40.8 | +28.3 [+16.7; +39.2] | 0.000 | 0.000 | 46/12 | 47% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 69.2 | 57.5 | +11.7 [+0.8; +22.5] | 0.049 | 0.244 | 29/15 | 58% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 69.2 | 18.3 | +50.8 [+40.0; +61.7] | 0.000 | 0.000 | 68/7 | 26% |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 69.2 | 65.8 | +3.3 [-6.7; +13.3] | 0.636 | 1.000 | 22/18 | 63% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 78.3 | 40.8 | +37.5 [+25.8; +49.2] | 0.000 | 0.000 | 56/11 | 44% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 78.3 | 57.5 | +20.8 [+10.0; +31.7] | 0.000 | 0.003 | 36/11 | 57% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 78.3 | 18.3 | +60.0 [+49.2; +70.0] | 0.000 | 0.000 | 79/7 | 19% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 78.3 | 65.8 | +12.5 [+5.0; +20.0] | 0.003 | 0.018 | 19/4 | 79% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 40.8 | 57.5 | -16.7 [-26.7; -6.7] | 0.002 | 0.018 | 10/30 | 61% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 40.8 | 18.3 | +22.5 [+10.8; +34.2] | 0.000 | 0.003 | 41/14 | 17% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 40.8 | 65.8 | -25.0 [-35.8; -13.3] | 0.000 | 0.001 | 12/42 | 54% |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 57.5 | 18.3 | +39.2 [+26.7; +50.8] | 0.000 | 0.000 | 60/13 | 11% |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 57.5 | 65.8 | -8.3 [-17.5; +0.8] | 0.121 | 0.364 | 12/22 | 67% |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 18.3 | 65.8 | -47.5 [-59.2; -35.0] | 0.000 | 0.000 | 12/69 | 12% |
### top1: on the 120 problems every run finished

| Run | Problems | Accuracy | Norm. utility | P(random at least as good) |
| --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/top1 | 120 | 34.2 | 75.7 | 0.202 |
| qwen3.7-flash · dellma-uniform/top1 | 120 | 64.2 | 87.8 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 120 | 74.2 | 91.6 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | 120 | 40.0 | 89.4 | 0.013 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 120 | 50.0 | 92.4 | <0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 120 | 10.8 | 66.4 | 1.000 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 120 | 56.7 | 88.5 | <0.001 |
### top1: paired differences, A - B

| A | B | Acc. A | Acc. B | Difference [95% CI], pp | p | p (Holm) | Only A / only B right | Same action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · dellma-uniform/top1 | 34.2 | 64.2 | -30.0 [-40.0; -20.0] | 0.000 | 0.000 | 6/42 | 54% |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 34.2 | 74.2 | -40.0 [-50.0; -29.2] | 0.000 | 0.000 | 6/54 | 47% |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | 34.2 | 40.0 | -5.8 [-15.8; +4.2] | 0.337 | 0.698 | 16/23 | 45% |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 34.2 | 50.0 | -15.8 [-25.8; -5.8] | 0.005 | 0.043 | 12/31 | 43% |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 34.2 | 10.8 | +23.3 [+13.3; +33.3] | 0.000 | 0.000 | 36/8 | 27% |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 34.2 | 56.7 | -22.5 [-32.5; -13.3] | 0.000 | 0.000 | 7/34 | 57% |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 64.2 | 74.2 | -10.0 [-20.0; +0.0] | 0.081 | 0.323 | 14/26 | 63% |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | 64.2 | 40.0 | +24.2 [+10.8; +37.5] | 0.001 | 0.008 | 50/21 | 37% |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 64.2 | 50.0 | +14.2 [+0.8; +26.7] | 0.046 | 0.232 | 41/24 | 42% |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 64.2 | 10.8 | +53.3 [+43.3; +62.5] | 0.000 | 0.000 | 66/2 | 26% |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 64.2 | 56.7 | +7.5 [-3.3; +18.3] | 0.233 | 0.698 | 27/18 | 59% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | 74.2 | 40.0 | +34.2 [+21.7; +46.7] | 0.000 | 0.000 | 56/15 | 39% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 74.2 | 50.0 | +24.2 [+10.8; +36.7] | 0.001 | 0.008 | 50/21 | 38% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 74.2 | 10.8 | +63.3 [+53.3; +72.5] | 0.000 | 0.000 | 80/4 | 16% |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 74.2 | 56.7 | +17.5 [+9.2; +25.8] | 0.000 | 0.001 | 25/4 | 74% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 40.0 | 50.0 | -10.0 [-17.5; -2.5] | 0.012 | 0.071 | 4/16 | 78% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 40.0 | 10.8 | +29.2 [+18.3; +39.2] | 0.000 | 0.000 | 43/8 | 18% |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 40.0 | 56.7 | -16.7 [-28.3; -5.0] | 0.008 | 0.055 | 16/36 | 52% |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 50.0 | 10.8 | +39.2 [+29.2; +49.2] | 0.000 | 0.000 | 52/5 | 18% |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 50.0 | 56.7 | -6.7 [-18.3; +5.0] | 0.341 | 0.698 | 23/31 | 51% |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 10.8 | 56.7 | -45.8 [-56.7; -34.2] | 0.000 | 0.000 | 8/63 | 15% |
### pairs: accuracy with peach and without

| Run | with peach | without peach |
| --- | --- | --- |
| qwen3.7-flash · dellma/pairs | 36.5 (63) | 50.9 (57) |
| qwen3.7-flash · dellma-uniform/pairs | 76.2 (63) | 61.4 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 93.7 (63) | 61.4 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 7.9 (63) | 77.2 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 46.0 (63) | 70.2 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 17.5 (63) | 19.3 (57) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 71.4 (63) | 59.6 (57) |
### pairs: paired differences with peach and without, A - B

| A | B | with peach: Difference [95% CI], pp | with peach: p | with peach: p (Holm) | without peach: Difference [95% CI], pp | without peach: p | without peach: p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · dellma-uniform/pairs | -39.7 [-54.0; -25.4] | 0.000 | 0.000 | -10.5 [-24.6; +3.5] | 0.238 | 1.000 |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | -57.1 [-69.8; -44.4] | 0.000 | 0.000 | -10.5 [-22.8; +0.0] | 0.146 | 1.000 |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +28.6 [+17.5; +39.7] | 0.000 | 0.000 | -26.3 [-38.6; -15.8] | 0.000 | 0.001 |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | -9.5 [-23.8; +4.8] | 0.307 | 0.615 | -19.3 [-33.3; -5.3] | 0.027 | 0.319 |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | +19.0 [+3.2; +34.9] | 0.036 | 0.143 | +31.6 [+14.0; +49.1] | 0.002 | 0.032 |
| qwen3.7-flash · dellma/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | -34.9 [-50.8; -19.0] | 0.000 | 0.002 | -8.8 [-21.1; +3.5] | 0.302 | 1.000 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | -17.5 [-28.6; -6.3] | 0.007 | 0.037 | +0.0 [-14.0; +14.0] | 1.000 | 1.000 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +68.3 [+57.1; +79.4] | 0.000 | 0.000 | -15.8 [-28.1; -3.5] | 0.035 | 0.387 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | +30.2 [+15.9; +44.4] | 0.000 | 0.002 | -8.8 [-22.8; +5.3] | 0.359 | 1.000 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | +58.7 [+44.4; +71.4] | 0.000 | 0.000 | +42.1 [+24.6; +59.6] | 0.000 | 0.001 |
| qwen3.7-flash · dellma-uniform/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | +4.8 [-9.5; +19.0] | 0.664 | 0.664 | +1.8 [-12.3; +15.8] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | +85.7 [+76.2; +93.7] | 0.000 | 0.000 | -15.8 [-28.1; -3.5] | 0.022 | 0.292 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | +47.6 [+34.9; +60.3] | 0.000 | 0.000 | -8.8 [-22.8; +5.3] | 0.332 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | +76.2 [+65.1; +85.7] | 0.000 | 0.000 | +42.1 [+22.8; +59.6] | 0.000 | 0.002 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | +22.2 [+11.1; +33.3] | 0.001 | 0.004 | +1.8 [-7.0; +10.5] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | -38.1 [-50.8; -27.0] | 0.000 | 0.000 | +7.0 [-7.0; +21.1] | 0.454 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | -9.5 [-20.6; +1.6] | 0.180 | 0.539 | +57.9 [+42.1; +73.7] | 0.000 | 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | -63.5 [-74.6; -50.8] | 0.000 | 0.000 | +17.5 [+5.3; +29.8] | 0.013 | 0.181 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | +28.6 [+14.3; +42.9] | 0.001 | 0.005 | +50.9 [+31.6; +68.4] | 0.000 | 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | -25.4 [-38.1; -12.7] | 0.000 | 0.003 | +10.5 [-1.8; +22.8] | 0.180 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | -54.0 [-68.3; -39.7] | 0.000 | 0.000 | -40.4 [-59.6; -19.3] | 0.001 | 0.010 |
### top1: accuracy with peach and without

| Run | with peach | without peach |
| --- | --- | --- |
| qwen3.7-flash · dellma/top1 | 25.4 (63) | 43.9 (57) |
| qwen3.7-flash · dellma-uniform/top1 | 76.2 (63) | 50.9 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 95.2 (63) | 50.9 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | 6.3 (63) | 77.2 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 19.0 (63) | 84.2 (57) |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 7.9 (63) | 14.0 (57) |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 61.9 (63) | 50.9 (57) |
### top1: paired differences with peach and without, A - B

| A | B | with peach: Difference [95% CI], pp | with peach: p | with peach: p (Holm) | without peach: Difference [95% CI], pp | without peach: p | without peach: p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · dellma-uniform/top1 | -50.8 [-63.5; -38.1] | 0.000 | 0.000 | -7.0 [-21.1; +5.3] | 0.454 | 1.000 |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | -69.8 [-81.0; -58.7] | 0.000 | 0.000 | -7.0 [-21.1; +7.0] | 0.454 | 1.000 |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | +19.0 [+9.5; +30.2] | 0.002 | 0.015 | -33.3 [-49.1; -17.5] | 0.000 | 0.002 |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | +6.3 [-6.3; +19.0] | 0.481 | 0.961 | -40.4 [-54.4; -26.3] | 0.000 | 0.000 |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | +17.5 [+6.3; +30.2] | 0.013 | 0.076 | +29.8 [+14.0; +45.6] | 0.002 | 0.014 |
| qwen3.7-flash · dellma/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | -36.5 [-49.2; -23.8] | 0.000 | 0.000 | -7.0 [-19.3; +5.3] | 0.424 | 1.000 |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | -19.0 [-30.2; -7.9] | 0.004 | 0.029 | +0.0 [-15.8; +17.5] | 1.000 | 1.000 |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | +69.8 [+57.1; +81.0] | 0.000 | 0.000 | -26.3 [-42.1; -10.5] | 0.004 | 0.033 |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | +57.1 [+42.9; +71.4] | 0.000 | 0.000 | -33.3 [-47.4; -19.3] | 0.000 | 0.001 |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | +68.3 [+55.6; +79.4] | 0.000 | 0.000 | +36.8 [+22.8; +50.9] | 0.000 | 0.000 |
| qwen3.7-flash · dellma-uniform/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | +14.3 [+0.0; +28.6] | 0.078 | 0.313 | +0.0 [-15.8; +17.5] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | +88.9 [+81.0; +95.2] | 0.000 | 0.000 | -26.3 [-38.6; -15.8] | 0.000 | 0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | +76.2 [+65.1; +85.7] | 0.000 | 0.000 | -33.3 [-47.4; -19.3] | 0.000 | 0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | +87.3 [+77.8; +95.2] | 0.000 | 0.000 | +36.8 [+21.1; +52.6] | 0.000 | 0.001 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | +33.3 [+22.2; +46.0] | 0.000 | 0.000 | +0.0 [-10.5; +8.8] | 1.000 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | -12.7 [-22.2; -3.2] | 0.021 | 0.107 | -7.0 [-17.5; +3.5] | 0.344 | 1.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | -1.6 [-11.1; +7.9] | 1.000 | 1.000 | +63.2 [+47.4; +77.2] | 0.000 | 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | -55.6 [-68.3; -42.9] | 0.000 | 0.000 | +26.3 [+14.0; +38.6] | 0.000 | 0.003 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | +11.1 [+0.0; +22.2] | 0.092 | 0.313 | +70.2 [+56.1; +82.5] | 0.000 | 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | -42.9 [-57.1; -28.6] | 0.000 | 0.000 | +33.3 [+21.1; +47.4] | 0.000 | 0.000 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | -54.0 [-68.3; -39.7] | 0.000 | 0.000 | -36.8 [-52.6; -21.1] | 0.000 | 0.002 |
### Same action from either half of the rankings, % (mean of 5 random splits)

| Run | Same action |
| --- | --- |
| qwen3.7-flash · dellma/pairs | 46.3 |
| qwen3.7-flash · dellma/top1 | 42.2 |
| qwen3.7-flash · dellma-uniform/pairs | 55.2 |
| qwen3.7-flash · dellma-uniform/top1 | 47.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/pairs | 77.0 |
| qwen3.7-flash · jev-1.14 · dellma-jev-forecasting/top1 | 79.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/pairs | 81.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-oracle/top1 | 79.7 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/pairs | 67.2 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled/top1 | 71.3 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/pairs | 48.8 |
| qwen3.7-flash · jev-1.14 · dellma-jev-shuffled-2/top1 | 57.0 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting/pairs | 69.7 |
| qwen3.7-flash · clef-2 · dellma-jev-forecasting/top1 | 71.3 |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma compare \
  runs/agriculture-2021/qwen3.7-flash/dellma runs/agriculture-2021/qwen3.7-flash/dellma-uniform runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-forecasting runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-oracle runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-shuffled runs/agriculture-2021/qwen3.7-flash/jev-1.14/dellma-jev-shuffled-2 runs/agriculture-2021/qwen3.7-flash/clef-2/dellma-jev-forecasting --split-by peach --stability --markdown
```
