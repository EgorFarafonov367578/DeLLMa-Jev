# State forecasts: agriculture-2021 / apple-avocado-grape-grapefruit-lemon-peach-pear

Probabilities are renormalized from cached verbal beliefs (LLM), Jev scores or equal weights.
A realized price/yield change is stable when |change| ≤ 5%.

| Run | climate condition | supply chain disruptions | apple price change | apple yield change | avocado price change | avocado yield change | grape price change | grape yield change | grapefruit price change | grapefruit yield change | lemon price change | lemon yield change | peach price change | peach yield change | pear price change | pear yield change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | drought: 41.7%<br>extreme heat: 33.3%<br>normal precipitation: 25.0% | moderate disruptions: 41.7%<br>severe disruptions: 33.3%<br>minimal disruptions: 25.0% | slight decrease (-5% to 0%): 41.7%<br>significant decrease (> -5%): 33.3%<br>increase (0% to +5%): 25.0% | slight increase (0% to +5%): 41.7%<br>significant increase (> +5%): 33.3%<br>decrease (< 0%): 25.0% | stable or slight decrease: 41.7%<br>significant decrease: 33.3%<br>increase: 25.0% | stable or slight decline: 50.0%<br>significant decline: 40.0%<br>increase: 10.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | stable or slight increase: 41.7%<br>significant increase: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | stable or slight decline: 50.0%<br>significant decline: 40.0%<br>increase: 10.0% | slight decrease: 41.7%<br>stable: 33.3%<br>increase: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% | stable or slight increase: 41.7%<br>significant increase: 33.3%<br>decrease: 25.0% | increase: 41.7%<br>stable: 33.3%<br>decrease: 25.0% |
| Jev (jev-1.14) | drought: 90.0%<br>extreme heat: 9.0%<br>normal precipitation: 1.0% | moderate disruptions: 87.0%<br>severe disruptions: 12.0%<br>minimal disruptions: 1.0% | slight decrease (-5% to 0%): 66.0%<br>significant decrease (> -5%): 8.0%<br>increase (0% to +5%): 26.0% | slight increase (0% to +5%): 71.0%<br>significant increase (> +5%): 7.0%<br>decrease (< 0%): 22.0% | stable or slight decrease: 85.0%<br>significant decrease: 3.0%<br>increase: 12.0% | stable or slight decline: 92.0%<br>significant decline: 5.0%<br>increase: 3.0% | increase: 89.0%<br>stable: 7.0%<br>decrease: 4.0% | increase: 70.0%<br>stable: 19.0%<br>decrease: 11.0% | increase: 54.0%<br>stable: 18.0%<br>decrease: 28.0% | stable or slight increase: 18.0%<br>significant increase: 1.0%<br>decrease: 81.0% | increase: 64.0%<br>stable: 22.0%<br>decrease: 14.0% | stable or slight decline: 95.0%<br>significant decline: 3.0%<br>increase: 2.0% | slight decrease: 12.0%<br>stable: 23.0%<br>increase: 65.0% | increase: 81.0%<br>stable: 13.0%<br>decrease: 6.0% | stable or slight increase: 85.0%<br>significant increase: 1.0%<br>decrease: 14.0% | increase: 92.0%<br>stable: 7.0%<br>decrease: 1.0% |
| Uniform | drought: 33.3%<br>extreme heat: 33.3%<br>normal precipitation: 33.3% | moderate disruptions: 33.3%<br>severe disruptions: 33.3%<br>minimal disruptions: 33.3% | slight decrease (-5% to 0%): 33.3%<br>significant decrease (> -5%): 33.3%<br>increase (0% to +5%): 33.3% | slight increase (0% to +5%): 33.3%<br>significant increase (> +5%): 33.3%<br>decrease (< 0%): 33.3% | stable or slight decrease: 33.3%<br>significant decrease: 33.3%<br>increase: 33.3% | stable or slight decline: 33.3%<br>significant decline: 33.3%<br>increase: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | stable or slight increase: 33.3%<br>significant increase: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | stable or slight decline: 33.3%<br>significant decline: 33.3%<br>increase: 33.3% | slight decrease: 33.3%<br>stable: 33.3%<br>increase: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% | stable or slight increase: 33.3%<br>significant increase: 33.3%<br>decrease: 33.3% | increase: 33.3%<br>stable: 33.3%<br>decrease: 33.3% |
| Actual | not observed | not observed | +23.0% (increase) | -5.3% (decrease) | +45.3% (increase) | +3.5% (stable) | +11.2% (increase) | -3.2% (stable) | -60.6% (decrease) | -5.5% (decrease) | -33.1% (decrease) | +13.3% (increase) | +16.8% (increase) | -5.8% (decrease) | +13.3% (increase) | +9.6% (increase) |

## Forecast quality on the observed variables

Brier score and log loss of each forecast against the realized category of every variable with an observed outcome; the same observed set is used for all forecasts, unobserved variables are gaps. Top-1 counts a hit when the forecast's unique argmax is the realized category; ties are the variables where several categories share the argmax. Probabilities are clipped below at 1e-15 in the log loss.

| Forecast | observed | top-1 | ties | Brier ↓ | log loss ↓ | mean p(actual) | confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | 14 | 4/14 (29%) | 0 | 0.760 | 1.272 | 29.9% | 43% |
| Jev (jev-1.14) | 14 | 6/14 (43%) | 0 | 0.755 | 1.264 | 45.2% | 78% |
| Uniform | 14 | 0/14 (0%) | 14 | 0.667 | 1.099 | 33.3% | 33% |

### Paired differences between forecasts, A - B

Mean over the observed variables of A's loss minus B's; below 0, A is the better forecast by that loss. The interval resamples the variables; p is the two-sided sign test on the variables where the forecasts differ. The last column is how far apart the two forecasts are: their mean total variation distance.

| A | B | Brier difference [95% CI] | A better / worse | p | log loss difference [95% CI] | A better / worse | p | distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM (qwen3.7-flash) | Jev (jev-1.14) | +0.005 [-0.265; +0.280] | 7 / 7 | 1.000 | +0.008 [-0.455; +0.449] | 6 / 8 | 0.791 | 0.377 |
| LLM (qwen3.7-flash) | Uniform | +0.093 [-0.011; +0.201] | 4 / 10 | 0.180 | +0.174 [-0.011; +0.382] | 4 / 9 | 0.267 | 0.105 |
| Jev (jev-1.14) | Uniform | +0.088 [-0.251; +0.430] | 6 / 8 | 0.791 | +0.165 [-0.401; +0.789] | 6 / 8 | 0.791 | 0.445 |

### Probability of the realized category, by variable

✓ top-1 hit · ≈ the argmax is tied · ✗ miss · — not observed.

| Variable | LLM (qwen3.7-flash) | Jev (jev-1.14) | Uniform | Actual |
| --- | --- | --- | --- | --- |
| climate condition | — | — | — | not observed |
| supply chain disruptions | — | — | — | not observed |
| apple price change | 25.0% ✗ | 26.0% ✗ | 33.3% ≈ | +23.0% (increase) |
| apple yield change | 25.0% ✗ | 22.0% ✗ | 33.3% ≈ | -5.3% (decrease) |
| avocado price change | 25.0% ✗ | 12.0% ✗ | 33.3% ≈ | +45.3% (increase) |
| avocado yield change | 50.0% ✓ | 92.0% ✓ | 33.3% ≈ | +3.5% (stable) |
| grape price change | 41.7% ✓ | 89.0% ✓ | 33.3% ≈ | +11.2% (increase) |
| grape yield change | 33.3% ✗ | 19.0% ✗ | 33.3% ≈ | -3.2% (stable) |
| grapefruit price change | 25.0% ✗ | 28.0% ✗ | 33.3% ≈ | -60.6% (decrease) |
| grapefruit yield change | 25.0% ✗ | 81.0% ✓ | 33.3% ≈ | -5.5% (decrease) |
| lemon price change | 25.0% ✗ | 14.0% ✗ | 33.3% ≈ | -33.1% (decrease) |
| lemon yield change | 10.0% ✗ | 2.0% ✗ | 33.3% ≈ | +13.3% (increase) |
| peach price change | 25.0% ✗ | 65.0% ✓ | 33.3% ≈ | +16.8% (increase) |
| peach yield change | 25.0% ✗ | 6.0% ✗ | 33.3% ≈ | -5.8% (decrease) |
| pear price change | 41.7% ✓ | 85.0% ✓ | 33.3% ≈ | +13.3% (increase) |
| pear yield change | 41.7% ✓ | 92.0% ✓ | 33.3% ≈ | +9.6% (increase) |

## Reproduce

The forecasts this table was made from were asked again on 2026-11-13 and are kept under the
suffix `.regenerated-2026-11-13`; the DeLLMa runs sampled from the first forecasts, which the
command reads by default. Put the second ones in their place for the duration of the command;
the `trap` puts the first forecasts back even if the command fails or is interrupted (should
anything stay swapped: `git checkout -- $A`, then delete `*.before.json`):

```bash
cd DeLLMa
A=artifacts/agriculture-2021/qwen3.7-flash
F="state_beliefs.jev-1.14 state_beliefs.uniform state_beliefs"
restore() { for f in $F; do mv -f $A/$f.before.json $A/$f.json; done; }
trap restore EXIT
for f in $F; do
  cp $A/$f.json $A/$f.before.json && cp $A/$f.regenerated-2026-11-13.json $A/$f.json
done
.venv/bin/dellma forecast-table \
  -d agriculture-2021 -l qwen3.7-flash \
  -p apple-avocado-grape-grapefruit-lemon-peach-pear -j jev-1.14
```
