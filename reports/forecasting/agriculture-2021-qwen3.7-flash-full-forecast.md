# State forecasts: agriculture-2021 / apple-avocado-grape-grapefruit-lemon-peach-pear

Probabilities are renormalized from cached verbal beliefs (LLM), Jev scores or equal weights.
A realized price/yield change is stable when |change| ≤ 5%.

| Run | climate condition | supply chain disruptions | apple price change | apple yield change | avocado price change | avocado yield change | grape price change | grape yield change | grapefruit price change | grapefruit yield change | lemon price change | lemon yield change | peach price change | peach yield change | pear price change | pear yield change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | drought: 41.7%<br>extreme heat: 33.3%<br>normal precipitation: 25.0% | moderate disruptions: 41.7%<br>severe disruptions: 33.3%<br>minimal disruptions: 25.0% | slight decrease: 41.7%<br>no significant change: 33.3%<br>increase: 25.0% | slight increase: 41.7%<br>significant increase: 33.3%<br>decrease: 25.0% | stable to slight decrease: 41.7%<br>significant decrease: 33.3%<br>increase: 25.0% | stable: 41.7%<br>slight increase: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | slight decrease: 41.7%<br>stable: 33.3%<br>increase: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | slight increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | slight increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | slight decrease: 41.7%<br>stable: 33.3%<br>increase: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | stable to slight increase: 41.7%<br>significant increase: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% |
| Jev (jev-1.14) | drought: 89.0%<br>extreme heat: 10.0%<br>normal precipitation: 1.0% | moderate disruptions: 86.0%<br>severe disruptions: 13.0%<br>minimal disruptions: 1.0% | slight decrease: 47.0%<br>no significant change: 34.0%<br>increase: 19.0% | slight increase: 69.0%<br>significant increase: 3.0%<br>decrease: 28.0% | stable to slight decrease: 85.0%<br>significant decrease: 3.0%<br>increase: 12.0% | stable: 40.0%<br>slight increase: 14.0%<br>decrease: 46.0% | increase: 90.0%<br>stable: 6.0%<br>decrease: 4.0% | slight decrease: 13.0%<br>stable: 16.0%<br>increase: 71.0% | increase: 51.0%<br>stable: 21.0%<br>decrease: 28.0% | slight increase: 8.0%<br>stable: 7.0%<br>decrease: 85.0% | increase: 60.0%<br>stable: 26.0%<br>decrease: 14.0% | slight increase: 12.0%<br>stable: 38.0%<br>decrease: 50.0% | slight decrease: 16.0%<br>stable: 28.0%<br>increase: 56.0% | increase: 81.0%<br>stable: 14.0%<br>decrease: 5.0% | stable to slight increase: 87.0%<br>significant increase: 1.0%<br>decrease: 12.0% | increase: 92.0%<br>stable: 7.0%<br>decrease: 1.0% |
| Jev (jev-1.16) | drought: 100.0%<br>extreme heat: 0.0%<br>normal precipitation: 0.0% | moderate disruptions: 97.0%<br>severe disruptions: 2.0%<br>minimal disruptions: 1.0% | slight decrease: 42.0%<br>no significant change: 23.0%<br>increase: 35.0% | slight increase: 40.0%<br>significant increase: 1.0%<br>decrease: 59.0% | stable to slight decrease: 94.0%<br>significant decrease: 2.0%<br>increase: 4.0% | stable: 25.0%<br>slight increase: 3.0%<br>decrease: 72.0% | increase: 80.0%<br>stable: 6.0%<br>decrease: 14.0% | slight decrease: 4.0%<br>stable: 3.0%<br>increase: 93.0% | increase: 86.0%<br>stable: 6.0%<br>decrease: 8.0% | slight increase: 2.0%<br>stable: 9.0%<br>decrease: 89.0% | increase: 82.0%<br>stable: 7.0%<br>decrease: 11.0% | slight increase: 4.0%<br>stable: 16.0%<br>decrease: 80.0% | slight decrease: 42.0%<br>stable: 4.0%<br>increase: 54.0% | increase: 97.0%<br>stable: 1.0%<br>decrease: 2.0% | stable to slight increase: 29.0%<br>significant increase: 0.0%<br>decrease: 71.0% | increase: 97.0%<br>stable: 1.0%<br>decrease: 2.0% |
| clef-2 | drought: 79.0%<br>extreme heat: 20.0%<br>normal precipitation: 1.0% | moderate disruptions: 85.0%<br>severe disruptions: 8.0%<br>minimal disruptions: 7.0% | slight decrease: 64.0%<br>no significant change: 19.0%<br>increase: 17.0% | slight increase: 41.0%<br>significant increase: 5.0%<br>decrease: 54.0% | stable to slight decrease: 77.0%<br>significant decrease: 5.0%<br>increase: 18.0% | stable: 25.0%<br>slight increase: 11.0%<br>decrease: 64.0% | increase: 49.0%<br>stable: 41.0%<br>decrease: 10.0% | slight decrease: 8.0%<br>stable: 12.0%<br>increase: 80.0% | increase: 66.0%<br>stable: 24.0%<br>decrease: 10.0% | slight increase: 7.0%<br>stable: 14.0%<br>decrease: 79.0% | increase: 52.0%<br>stable: 38.0%<br>decrease: 10.0% | slight increase: 20.0%<br>stable: 39.0%<br>decrease: 41.0% | slight decrease: 48.0%<br>stable: 39.0%<br>increase: 13.0% | increase: 78.0%<br>stable: 13.0%<br>decrease: 9.0% | stable to slight increase: 60.0%<br>significant increase: 7.0%<br>decrease: 33.0% | increase: 95.0%<br>stable: 3.0%<br>decrease: 2.0% |
| Uniform | drought: 33.3%<br>extreme heat: 33.3%<br>normal precipitation: 33.3% | moderate disruptions: 33.3%<br>severe disruptions: 33.3%<br>minimal disruptions: 33.3% | slight decrease: 33.3%<br>no significant change: 33.3%<br>increase: 33.3% | slight increase: 33.3%<br>significant increase: 33.3%<br>decrease: 33.3% | stable to slight decrease: 33.3%<br>significant decrease: 33.3%<br>increase: 33.3% | stable: 33.3%<br>slight increase: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | slight decrease: 33.3%<br>stable: 33.3%<br>increase: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | slight increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | slight increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | slight decrease: 33.3%<br>stable: 33.3%<br>increase: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | stable to slight increase: 33.3%<br>significant increase: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% |
| Actual | not observed | not observed | +23.0% (increase) | -5.3% (decrease) | +45.3% (increase) | +3.5% (stable) | +11.2% (increase) | -3.2% (stable) | -60.6% (decrease) | -5.5% (decrease) | -33.1% (decrease) | +13.3% (increase) | +16.8% (increase) | -5.8% (decrease) | +13.3% (increase) | +9.6% (increase) |

## Forecast quality on the observed variables

Brier score and log loss of each forecast against the realized category of every variable with an observed outcome; the same observed set is used for all forecasts, unobserved variables are gaps. Top-1 counts a hit when the forecast's unique argmax is the realized category; ties are the variables where several categories share the argmax. Probabilities are clipped below at 1e-15 in the log loss.

| Forecast | observed | top-1 | ties | Brier ↓ | log loss ↓ | mean p(actual) | confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | 14 | 5/14 (36%) | 0 | 0.716 | 1.183 | 31.5% | 42% |
| Jev (jev-1.14) | 14 | 5/14 (36%) | 0 | 0.745 | 1.231 | 41.7% | 69% |
| Jev (jev-1.16) | 14 | 5/14 (36%) | 0 | 0.979 | 1.698 | 35.7% | 78% |
| clef-2 | 14 | 5/14 (36%) | 0 | 0.861 | 1.413 | 33.6% | 65% |
| Uniform | 14 | 0/14 (0%) | 14 | 0.667 | 1.099 | 33.3% | 33% |

### Paired differences between forecasts, A - B

Mean over the observed variables of A's loss minus B's; below 0, A is the better forecast by that loss. The interval resamples the variables; p is the two-sided sign test on the variables where the forecasts differ. The last column is how far apart the two forecasts are: their mean total variation distance.

| A | B | Brier difference [95% CI] | A better / worse | p | log loss difference [95% CI] | A better / worse | p | distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | Jev (jev-1.14) | -0.029 [-0.289; +0.238] | 8 / 6 | 0.791 | -0.047 [-0.493; +0.379] | 7 / 7 | 1.000 | 0.344 |
| LLM (qwen3.7-flash) | Jev (jev-1.16) | -0.263 [-0.618; +0.106] | 8 / 6 | 0.791 | -0.515 [-1.214; +0.162] | 8 / 6 | 0.791 | 0.457 |
| LLM (qwen3.7-flash) | clef-2 | -0.145 [-0.371; +0.101] | 9 / 5 | 0.424 | -0.230 [-0.588; +0.158] | 9 / 5 | 0.424 | 0.313 |
| LLM (qwen3.7-flash) | Uniform | +0.050 [-0.034; +0.133] | 5 / 9 | 0.424 | +0.085 [-0.041; +0.210] | 5 / 8 | 0.581 | 0.083 |
| Jev (jev-1.14) | Jev (jev-1.16) | -0.234 [-0.445; -0.014] | 10 / 4 | 0.180 | -0.468 [-0.833; -0.098] | 10 / 4 | 0.180 | 0.224 |
| Jev (jev-1.14) | clef-2 | -0.116 [-0.299; +0.066] | 9 / 5 | 0.424 | -0.183 [-0.501; +0.115] | 9 / 5 | 0.424 | 0.175 |
| Jev (jev-1.14) | Uniform | +0.078 [-0.214; +0.367] | 6 / 8 | 0.791 | +0.132 [-0.332; +0.611] | 6 / 8 | 0.791 | 0.368 |
| Jev (jev-1.16) | clef-2 | +0.118 [-0.108; +0.328] | 6 / 8 | 0.791 | +0.285 [-0.186; +0.753] | 7 / 6 | 1.000 | 0.214 |
| Jev (jev-1.16) | Uniform | +0.312 [-0.061; +0.675] | 6 / 8 | 0.791 | +0.600 [-0.090; +1.307] | 6 / 8 | 0.791 | 0.462 |
| clef-2 | Uniform | +0.194 [-0.069; +0.442] | 5 / 9 | 0.424 | +0.314 [-0.108; +0.716] | 5 / 9 | 0.424 | 0.337 |

### Probability of the realized category, by variable

✓ top-1 hit · ≈ the argmax is tied · ✗ miss · — not observed.

| Variable | LLM (qwen3.7-flash) | Jev (jev-1.14) | Jev (jev-1.16) | clef-2 | Uniform | Actual |
| --- | --- | --- | --- | --- | --- | --- |
| climate condition | — | — | — | — | — | not observed |
| supply chain disruptions | — | — | — | — | — | not observed |
| apple price change | 25.0% ✗ | 19.0% ✗ | 35.0% ✗ | 17.0% ✗ | 33.3% ≈ | +23.0% (increase) |
| apple yield change | 25.0% ✗ | 28.0% ✗ | 59.0% ✓ | 54.0% ✓ | 33.3% ≈ | -5.3% (decrease) |
| avocado price change | 25.0% ✗ | 12.0% ✗ | 4.0% ✗ | 18.0% ✗ | 33.3% ≈ | +45.3% (increase) |
| avocado yield change | 41.7% ✓ | 40.0% ✗ | 25.0% ✗ | 25.0% ✗ | 33.3% ≈ | +3.5% (stable) |
| grape price change | 41.7% ✓ | 90.0% ✓ | 80.0% ✓ | 49.0% ✓ | 33.3% ≈ | +11.2% (increase) |
| grape yield change | 33.3% ✗ | 16.0% ✗ | 3.0% ✗ | 12.0% ✗ | 33.3% ≈ | -3.2% (stable) |
| grapefruit price change | 25.0% ✗ | 28.0% ✗ | 8.0% ✗ | 10.0% ✗ | 33.3% ≈ | -60.6% (decrease) |
| grapefruit yield change | 25.0% ✗ | 85.0% ✓ | 89.0% ✓ | 79.0% ✓ | 33.3% ≈ | -5.5% (decrease) |
| lemon price change | 25.0% ✗ | 14.0% ✗ | 11.0% ✗ | 10.0% ✗ | 33.3% ≈ | -33.1% (decrease) |
| lemon yield change | 41.7% ✓ | 12.0% ✗ | 4.0% ✗ | 20.0% ✗ | 33.3% ≈ | +13.3% (increase) |
| peach price change | 25.0% ✗ | 56.0% ✓ | 54.0% ✓ | 13.0% ✗ | 33.3% ≈ | +16.8% (increase) |
| peach yield change | 25.0% ✗ | 5.0% ✗ | 2.0% ✗ | 9.0% ✗ | 33.3% ≈ | -5.8% (decrease) |
| pear price change | 41.7% ✓ | 87.0% ✓ | 29.0% ✗ | 60.0% ✓ | 33.3% ≈ | +13.3% (increase) |
| pear yield change | 41.7% ✓ | 92.0% ✓ | 97.0% ✓ | 95.0% ✓ | 33.3% ≈ | +9.6% (increase) |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma forecast-table \
  --domain agriculture-2021 --llm qwen3.7-flash --problem apple-avocado-grape-grapefruit-lemon-peach-pear --jev jev-1.14,jev-1.16,clef-2
```
