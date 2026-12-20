# State forecasts: agriculture-2021-grid / apple-avocado-grape-grapefruit-lemon-peach-pear

Probabilities are renormalized from cached verbal beliefs (LLM), Jev scores or equal weights.
A realized price/yield change is stable when |change| ≤ 5%.

| Run | climate condition | supply chain disruptions | apple price change | apple yield change | avocado price change | avocado yield change | grape price change | grape yield change | grapefruit price change | grapefruit yield change | lemon price change | lemon yield change | peach price change | peach yield change | pear price change | pear yield change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | drought: 41.7%<br>heat dome/extreme heat: 33.3%<br>normal/average conditions: 25.0% | moderate disruptions: 41.7%<br>severe disruptions: 33.3%<br>minimal/no disruptions: 25.0% | decrease (more than 5%): 25.0%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 25.0%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 25.0% | decrease (more than 5%): 33.3%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 25.0% | decrease (more than 5%): 25.0%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 41.7% | decrease (more than 5%): 25.0%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 25.0%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 41.7% | decrease (more than 5%): 41.7%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 25.0% | decrease (more than 5%): 25.0%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 41.7% | decrease (more than 5%): 41.7%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 25.0% | decrease (more than 5%): 25.0%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 25.0%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 41.7% | decrease (more than 5%): 25.0%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 25.0%<br>stable (within 5%): 41.7%<br>increase (more than 5%): 33.3% |
| Jev (jev-1.14) | drought: 78.0%<br>heat dome/extreme heat: 20.0%<br>normal/average conditions: 2.0% | moderate disruptions: 90.0%<br>severe disruptions: 9.0%<br>minimal/no disruptions: 1.0% | decrease (more than 5%): 11.0%<br>stable (within 5%): 80.0%<br>increase (more than 5%): 9.0% | decrease (more than 5%): 6.0%<br>stable (within 5%): 81.0%<br>increase (more than 5%): 13.0% | decrease (more than 5%): 16.0%<br>stable (within 5%): 64.0%<br>increase (more than 5%): 20.0% | decrease (more than 5%): 30.0%<br>stable (within 5%): 65.0%<br>increase (more than 5%): 5.0% | decrease (more than 5%): 2.0%<br>stable (within 5%): 13.0%<br>increase (more than 5%): 85.0% | decrease (more than 5%): 4.0%<br>stable (within 5%): 21.0%<br>increase (more than 5%): 75.0% | decrease (more than 5%): 21.0%<br>stable (within 5%): 26.0%<br>increase (more than 5%): 53.0% | decrease (more than 5%): 79.0%<br>stable (within 5%): 18.0%<br>increase (more than 5%): 3.0% | decrease (more than 5%): 6.0%<br>stable (within 5%): 27.0%<br>increase (more than 5%): 67.0% | decrease (more than 5%): 20.0%<br>stable (within 5%): 77.0%<br>increase (more than 5%): 3.0% | decrease (more than 5%): 13.0%<br>stable (within 5%): 71.0%<br>increase (more than 5%): 16.0% | decrease (more than 5%): 5.0%<br>stable (within 5%): 12.0%<br>increase (more than 5%): 83.0% | decrease (more than 5%): 15.0%<br>stable (within 5%): 70.0%<br>increase (more than 5%): 15.0% | decrease (more than 5%): 3.0%<br>stable (within 5%): 10.0%<br>increase (more than 5%): 87.0% |
| Jev (jev-1.16) | drought: 100.0%<br>heat dome/extreme heat: 0.0%<br>normal/average conditions: 0.0% | moderate disruptions: 97.0%<br>severe disruptions: 2.0%<br>minimal/no disruptions: 1.0% | decrease (more than 5%): 23.0%<br>stable (within 5%): 63.0%<br>increase (more than 5%): 14.0% | decrease (more than 5%): 6.0%<br>stable (within 5%): 90.0%<br>increase (more than 5%): 4.0% | decrease (more than 5%): 38.0%<br>stable (within 5%): 54.0%<br>increase (more than 5%): 8.0% | decrease (more than 5%): 48.0%<br>stable (within 5%): 51.0%<br>increase (more than 5%): 1.0% | decrease (more than 5%): 23.0%<br>stable (within 5%): 27.0%<br>increase (more than 5%): 50.0% | decrease (more than 5%): 2.0%<br>stable (within 5%): 5.0%<br>increase (more than 5%): 93.0% | decrease (more than 5%): 6.0%<br>stable (within 5%): 23.0%<br>increase (more than 5%): 71.0% | decrease (more than 5%): 83.0%<br>stable (within 5%): 14.0%<br>increase (more than 5%): 3.0% | decrease (more than 5%): 4.0%<br>stable (within 5%): 15.0%<br>increase (more than 5%): 81.0% | decrease (more than 5%): 12.0%<br>stable (within 5%): 87.0%<br>increase (more than 5%): 1.0% | decrease (more than 5%): 19.0%<br>stable (within 5%): 76.0%<br>increase (more than 5%): 5.0% | decrease (more than 5%): 2.0%<br>stable (within 5%): 5.0%<br>increase (more than 5%): 93.0% | decrease (more than 5%): 42.0%<br>stable (within 5%): 40.0%<br>increase (more than 5%): 18.0% | decrease (more than 5%): 2.0%<br>stable (within 5%): 3.0%<br>increase (more than 5%): 95.0% |
| clef-2 | drought: 83.0%<br>heat dome/extreme heat: 12.0%<br>normal/average conditions: 5.0% | moderate disruptions: 86.0%<br>severe disruptions: 9.0%<br>minimal/no disruptions: 5.0% | decrease (more than 5%): 36.0%<br>stable (within 5%): 45.0%<br>increase (more than 5%): 19.0% | decrease (more than 5%): 29.0%<br>stable (within 5%): 59.0%<br>increase (more than 5%): 12.0% | decrease (more than 5%): 24.0%<br>stable (within 5%): 64.0%<br>increase (more than 5%): 12.0% | decrease (more than 5%): 53.5%<br>stable (within 5%): 38.6%<br>increase (more than 5%): 7.9% | decrease (more than 5%): 9.0%<br>stable (within 5%): 44.0%<br>increase (more than 5%): 47.0% | decrease (more than 5%): 8.0%<br>stable (within 5%): 27.0%<br>increase (more than 5%): 65.0% | decrease (more than 5%): 8.0%<br>stable (within 5%): 21.0%<br>increase (more than 5%): 71.0% | decrease (more than 5%): 76.8%<br>stable (within 5%): 18.2%<br>increase (more than 5%): 5.1% | decrease (more than 5%): 12.9%<br>stable (within 5%): 49.5%<br>increase (more than 5%): 37.6% | decrease (more than 5%): 21.0%<br>stable (within 5%): 67.0%<br>increase (more than 5%): 12.0% | decrease (more than 5%): 50.0%<br>stable (within 5%): 36.0%<br>increase (more than 5%): 14.0% | decrease (more than 5%): 13.0%<br>stable (within 5%): 22.0%<br>increase (more than 5%): 65.0% | decrease (more than 5%): 26.0%<br>stable (within 5%): 40.0%<br>increase (more than 5%): 34.0% | decrease (more than 5%): 3.0%<br>stable (within 5%): 4.0%<br>increase (more than 5%): 93.1% |
| Uniform | drought: 33.3%<br>heat dome/extreme heat: 33.3%<br>normal/average conditions: 33.3% | moderate disruptions: 33.3%<br>severe disruptions: 33.3%<br>minimal/no disruptions: 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% | decrease (more than 5%): 33.3%<br>stable (within 5%): 33.3%<br>increase (more than 5%): 33.3% |
| Actual | not observed | not observed | +23.0% (increase) | -5.3% (decrease) | +45.3% (increase) | +3.5% (stable) | +11.2% (increase) | -3.2% (stable) | -60.6% (decrease) | -5.5% (decrease) | -33.1% (decrease) | +13.3% (increase) | +16.8% (increase) | -5.8% (decrease) | +13.3% (increase) | +9.6% (increase) |

## Forecast quality on the observed variables

Brier score and log loss of each forecast against the realized category of every variable with an observed outcome; the same observed set is used for all forecasts, unobserved variables are gaps. Top-1 counts a hit when the forecast's unique argmax is the realized category; ties are the variables where several categories share the argmax. Probabilities are clipped below at 1e-15 in the log loss.

| Forecast | observed | top-1 | ties | Brier ↓ | log loss ↓ | mean p(actual) | confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | 14 | 4/14 (29%) | 0 | 0.704 | 1.158 | 32.1% | 42% |
| Jev (jev-1.14) | 14 | 4/14 (29%) | 0 | 0.977 | 1.712 | 31.3% | 74% |
| Jev (jev-1.16) | 14 | 4/14 (29%) | 0 | 1.141 | 2.226 | 24.9% | 74% |
| clef-2 | 14 | 3/14 (21%) | 0 | 0.866 | 1.439 | 31.2% | 60% |
| Uniform | 14 | 0/14 (0%) | 14 | 0.667 | 1.099 | 33.3% | 33% |

### Paired differences between forecasts, A - B

Mean over the observed variables of A's loss minus B's; below 0, A is the better forecast by that loss. The interval resamples the variables; p is the two-sided sign test on the variables where the forecasts differ. The last column is how far apart the two forecasts are: their mean total variation distance.

| A | B | Brier difference [95% CI] | A better / worse | p | log loss difference [95% CI] | A better / worse | p | distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | Jev (jev-1.14) | -0.273 [-0.527; -0.002] | 10 / 4 | 0.180 | -0.554 [-1.039; -0.067] | 10 / 4 | 0.180 | 0.342 |
| LLM (qwen3.7-flash) | Jev (jev-1.16) | -0.437 [-0.715; -0.140] | 10 / 4 | 0.180 | -1.068 [-1.700; -0.440] | 10 / 4 | 0.180 | 0.362 |
| LLM (qwen3.7-flash) | clef-2 | -0.162 [-0.325; +0.028] | 10 / 4 | 0.180 | -0.281 [-0.573; +0.032] | 9 / 5 | 0.424 | 0.250 |
| LLM (qwen3.7-flash) | Uniform | +0.038 [-0.034; +0.109] | 4 / 10 | 0.180 | +0.060 [-0.050; +0.169] | 4 / 6 | 0.754 | 0.083 |
| Jev (jev-1.14) | Jev (jev-1.16) | -0.164 [-0.284; -0.040] | 10 / 4 | 0.180 | -0.514 [-0.825; -0.210] | 9 / 4 | 0.267 | 0.160 |
| Jev (jev-1.14) | clef-2 | +0.111 [-0.078; +0.302] | 5 / 9 | 0.424 | +0.272 [-0.109; +0.674] | 6 / 8 | 0.791 | 0.208 |
| Jev (jev-1.14) | Uniform | +0.310 [-0.009; +0.605] | 4 / 10 | 0.180 | +0.613 [+0.047; +1.177] | 4 / 10 | 0.180 | 0.407 |
| Jev (jev-1.16) | clef-2 | +0.275 [+0.113; +0.448] | 4 / 10 | 0.180 | +0.787 [+0.374; +1.242] | 4 / 10 | 0.180 | 0.199 |
| Jev (jev-1.16) | Uniform | +0.475 [+0.132; +0.790] | 4 / 10 | 0.180 | +1.127 [+0.421; +1.831] | 4 / 10 | 0.180 | 0.420 |
| clef-2 | Uniform | +0.199 [-0.028; +0.407] | 4 / 10 | 0.180 | +0.341 [-0.041; +0.706] | 5 / 9 | 0.424 | 0.290 |

### Probability of the realized category, by variable

✓ top-1 hit · ≈ the argmax is tied · ✗ miss · — not observed.

| Variable | LLM (qwen3.7-flash) | Jev (jev-1.14) | Jev (jev-1.16) | clef-2 | Uniform | Actual |
| --- | --- | --- | --- | --- | --- | --- |
| climate condition | — | — | — | — | — | not observed |
| supply chain disruptions | — | — | — | — | — | not observed |
| apple price change | 33.3% ✗ | 9.0% ✗ | 14.0% ✗ | 19.0% ✗ | 33.3% ≈ | +23.0% (increase) |
| apple yield change | 25.0% ✗ | 6.0% ✗ | 6.0% ✗ | 29.0% ✗ | 33.3% ≈ | -5.3% (decrease) |
| avocado price change | 25.0% ✗ | 20.0% ✗ | 8.0% ✗ | 12.0% ✗ | 33.3% ≈ | +45.3% (increase) |
| avocado yield change | 41.7% ✓ | 65.0% ✓ | 51.0% ✓ | 38.6% ✗ | 33.3% ≈ | +3.5% (stable) |
| grape price change | 41.7% ✓ | 85.0% ✓ | 50.0% ✓ | 47.0% ✓ | 33.3% ≈ | +11.2% (increase) |
| grape yield change | 41.7% ✓ | 21.0% ✗ | 5.0% ✗ | 27.0% ✗ | 33.3% ≈ | -3.2% (stable) |
| grapefruit price change | 25.0% ✗ | 21.0% ✗ | 6.0% ✗ | 8.0% ✗ | 33.3% ≈ | -60.6% (decrease) |
| grapefruit yield change | 41.7% ✓ | 79.0% ✓ | 83.0% ✓ | 76.8% ✓ | 33.3% ≈ | -5.5% (decrease) |
| lemon price change | 25.0% ✗ | 6.0% ✗ | 4.0% ✗ | 12.9% ✗ | 33.3% ≈ | -33.1% (decrease) |
| lemon yield change | 25.0% ✗ | 3.0% ✗ | 1.0% ✗ | 12.0% ✗ | 33.3% ≈ | +13.3% (increase) |
| peach price change | 33.3% ✗ | 16.0% ✗ | 5.0% ✗ | 14.0% ✗ | 33.3% ≈ | +16.8% (increase) |
| peach yield change | 25.0% ✗ | 5.0% ✗ | 2.0% ✗ | 13.0% ✗ | 33.3% ≈ | -5.8% (decrease) |
| pear price change | 33.3% ✗ | 15.0% ✗ | 18.0% ✗ | 34.0% ✗ | 33.3% ≈ | +13.3% (increase) |
| pear yield change | 33.3% ✗ | 87.0% ✓ | 95.0% ✓ | 93.1% ✓ | 33.3% ≈ | +9.6% (increase) |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma forecast-table \
  --domain agriculture-2021-grid --llm qwen3.7-flash --problem apple-avocado-grape-grapefruit-lemon-peach-pear --jev jev-1.14,jev-1.16,clef-2
```
