# Evaluation methodology for LLM decision-making under uncertainty, and synthetic environments with known ground truth

Context for the report writer: DeLLMa (arXiv 2402.02392) evaluates on Agriculture and Stocks. Each domain has 120 instances, which are all subsets of size 2–7 of the same 7 actions (2^7 − 1 − 7 = 120, so it is the complete power set minus singletons), scored against ONE realized outcome vector. The user's method CoT-Jev scores +24 accuracy points on Agriculture and about −9 on Stocks. The repo artifacts are named `agriculture-2021` and `stocks-2023-12`, which suggests the code is already parameterized by year or month. That matters for the multi-realization designs below.

## Q1. Why the current setup is statistically weak, and how to quantify uncertainty properly

### Takeaway
With one shared outcome realization, the 120 instances are not 120 independent observations. Accuracy is a deterministic function of how the method orders 7 items, dominated by the top 2–3 pairwise orderings. A single swapped pair at the top moves accuracy by about 27 points. Standard error bars (CLT, McNemar over 120 instances) are therefore invalid. The only honest ways to make claims are: (a) say the claims are conditional on this one realization and quantify only run-to-run LLM noise, or (b) add more independent realizations (more years/months, or synthetic worlds), which become the clusters.

### Cited Findings
- **DeLLMa's own evaluation design.**
  - Agriculture has 120 instances built by enumerating combinations of 7 fruits (apple, avocado, grape, grapefruit, lemon, peach, pear). Utility is "price × yield reported in the forthcoming year" (USDA/California statistics).
  - Stocks has 120 instances over 7 tickers (AMD, DIS, GME, GOOGL, META, NVDA, SPY): buy on 2023-12-01, sell on 2023-12-29.
  - The optimal action is the one that maximizes ground-truth (realized) utility. Each instance has a single realized outcome.
  - Metrics are accuracy, normalized utility (chosen action's realized utility divided by the optimum, in Appendix B), and calibration (ECE/NLL) of state forecasts.
  - No error bars, confidence intervals or significance tests were found in the text read. The headline claim is "up to a 40% increase" in accuracy.
  - Source: [DeLLMa, arXiv 2402.02392](https://arxiv.org/html/2402.02392). Caveat: the fetch tool summarized this. A second pass over the later part of the HTML found no definitions of normalized utility, seeds or error bars, so the ECE/NLL "Table 1" claim should be checked against the PDF.
- **DeLLMa's state sampling.** Per the prompts, "states are sampled from the state belief distribution you provided and actions are sampled uniformly from the action space". The ranking prompts show 32 sampled pairs. So each run is stochastic in both the LLM outputs and the state/action sampling. Source: [DeLLMa, arXiv 2402.02392 (appendix prompts)](https://arxiv.org/html/2402.02392).
- **Miller (2024), "Adding Error Bars to Evals" (Anthropic; arXiv 2411.00640, 1 Nov 2024).** Source: [Miller 2024, HTML](https://arxiv.org/html/2411.00640v1); [abs](https://arxiv.org/abs/2411.00640).
  - *Framing.* Eval questions are treated as drawn from an unseen super-population.
  - *Basic SE.* SE = √(Var(s)/n). For binary scores, SE = √(s̄(1−s̄)/n).
  - *Clustered SE.* When questions share a source, use SE_clustered = (SE_CLT² + (1/n²) Σ_c Σ_i Σ_{j≠i} (s_{i,c} − s̄)(s_{j,c} − s̄))^{1/2}. In the DROP example the clustered SE was about 3× the naive SE. Report the number of clusters alongside the number of questions.
  - *Paired comparison.* SE_{A−B,paired} = √(Var(s_A − s_B)/n) = √(SE_A² + SE_B² − 2·SE_A·SE_B·Corr(s_A, s_B)). Positive correlation between the models gives a "free" variance reduction.
  - *Resampling.* Answer each question K times and average. Do not pool K·N answers as if they were independent. Do not lower the temperature to reduce variance.
  - *Power.* n = (z_{α/2} + z_β)² (ω² + σ_A²/K_A + σ_B²/K_B) / δ², with ω² = Var(x_A) + Var(x_B) − 2Cov(x_A, x_B). Worked example: δ = 3 points, 80% power → n ≈ 969 (hence "≥ ~1000 questions"). With n = 198, raising K from 1 to 10 cuts the MDE from 13.2% to 7.5%. Cluster-adjusted versions are in Appendix C.
  - *Five recommendations.* CLT SEs; clustered SEs for related groups; resampling plus next-token probabilities for variance reduction; question-level paired differences; power analysis.
- **Bowyer, Aitchison & Ivanova (ICML 2025 Spotlight position paper; arXiv 2503.01747).** CLT-based intervals are unreliable for evals with fewer than a few hundred datapoints. The authors recommend alternative frequentist and Bayesian methods and ship the library [github.com/sambowyer/bayes_evals](https://github.com/sambowyer/bayes_evals). The specific methods were not verified from the abstract. Source: [arXiv 2503.01747](https://arxiv.org/abs/2503.01747).
- **Cameron & Miller (2015), "A Practitioner's Guide to Cluster-Robust Inference," J. Human Resources 50(2):317–372.** Covers the few-clusters problem and the wild cluster bootstrap (Cameron, Gelbach & Miller 2008), and compares rejection rates of the Rademacher and Webb 6-point wild cluster bootstrap. A secondary blog attributes a "fewer than ~40 clusters" rule of thumb to the guide; this is not verified. Sources: [IDEAS/RePEc](https://ideas.repec.org/a/uwp/jhriss/v50y2015i2p317-372.html), [eScholarship PDF](https://escholarship.org/content/qt1jq5d0pq/qt1jq5d0pq.pdf), [MetricGate blog (secondary)](https://metricgate.com/blogs/wild-bootstrap-clustered-inference/).

### Inferences
These are the agent's own derivations; they need no external source but should be checked.

- **Combinatorics of the 7-item power set.** Let the true realized ranking be r1 > r2 > … > r7. Item r_k is the true best in exactly 2^{7−k} − 1 of the 120 instances: 63, 31, 15, 7, 3, 1, 0.
  - **Over half the score is one item.** 52.5% of the instances are decided by whether the method picks r1 whenever r1 is available.
  - **Random baseline.** Uniform random choice has expected accuracy Σ_s C(7,s)/s / 120 ≈ 30.4%.
- **One swapped pair can explain the whole Agriculture gain.** Suppose a method's choices follow a fixed total order over the 7 items, which is roughly true if beliefs and utilities are stable across instances. If that order equals the truth except for one adjacent swap (r_k ↔ r_{k+1}), it loses exactly 2^{6−k} instances:
  - k=1: 32 instances = 26.7 points
  - k=2: 16 = 13.3 points
  - k=3: 8 = 6.7 points
  - k=4: 4 = 3.3 points
  - So +24 on Agriculture is about the size of fixing the top pair (r1 vs r2), and −9 on Stocks is about one swap at rank 2–3 or 3–4.
- **Effective sample size.** For the question "does the method form better decisions in this world?", the effective sample is closer to "a handful of pairwise orderings among 21 pairs, heavily weighted toward the top" than to 120. For the question "is the method better in general?", n = 1 world per domain, i.e. 2 worlds in total, with opposite signs. The data cannot support a population-level claim.
- **What standard tests do and do not measure.**
  - McNemar's test, or a paired bootstrap over the 120 instances, treats instances as exchangeable and independent. Both assumptions fail, so these p-values overstate confidence.
  - A permutation or bootstrap over LLM reruns (seeds × sampled state-action pairs) is valid, but it only quantifies run-to-run noise conditional on the realization. It answers "is the difference reproducible?", not "is the method better?".
- **Recommended uncertainty protocol for the existing data.**
  1. Run each method R ≥ 5–10 times with different seeds. Report the mean accuracy and normalized utility with a bootstrap over runs, and the paired per-instance differences averaged over runs (Miller's K-resampling).
  2. Report the method's implied ranking of the 7 items: from the aggregate pick frequencies or the expected utilities. Also report Kendall τ against the realized ranking, and the specific pairs it gets wrong. This exposes the "one swap" mechanism directly.
  3. Do a leave-one-product-out (jackknife over the 7 products) analysis: accuracy on the 57 subsets that exclude each product. This shows sensitivity to a single item, e.g. whether the gain disappears when the top product is removed. With only 7 "clusters", formal cluster-robust inference is unreliable (the few-clusters problem in Cameron & Miller), so treat this as descriptive.
  4. The real fix is more independent outcome realizations: other years for Agriculture, other months or windows for Stocks. Then cluster by realization, run a paired comparison of the methods per realization, and use a sign test or a wild cluster bootstrap over realizations.
  5. With W realizations, a sign test needs W ≥ 6 for a two-sided p < 0.05 even if every realization favors the method. So aim for ≥ 10–20 worlds per domain.
- **Contamination.** Using past years or months as extra realizations raises the risk that the model already knows the realized outcome, if the window falls before its training cutoff. Mitigations: use windows after the cutoff, anonymize the product names, or use the synthetic designs in Q3.

### Gaps
- Not verified: Bowyer et al.'s exact recommended methods (Bayesian Beta-binomial? Wilson? clustered?). The full text was not read.
- No paper was found that specifically analyzes the "power set of one item pool with a shared outcome" design. The combinatorial analysis above is original reasoning.
- Not verified from Cameron & Miller's text: the "<~40 clusters" threshold.
- Not fetched: Dror et al. 2018, "The Hitchhiker's Guide to Testing Statistical Significance in NLP" (ACL), a standard reference for paired and permutation tests in NLP. Cite it only after checking.

## Q2. Metrics beyond accuracy: regret, ex-ante vs realized optimality, scoring rules

### Takeaway
Accuracy against a single realized outcome mixes up a good decision with a good outcome. Under a known (or simulated) outcome distribution, the right primary metric is normalized expected-utility regret against the Bayes-optimal action. It should be decomposed into belief error (forecast quality, measured by proper scoring rules and KL to the true distribution) and action or utility error (the optimization residual, given the method's own beliefs). Sun, Wang, Hartline & Hullman (2026) give an exact additive decomposition that fits DeLLMa's pipeline.

### Cited Findings
- **Sun, Wang, Hartline & Hullman, "Diagnosing and Improving Probabilistic Reasoning in Large Language Models" (arXiv 2609.38005, v1 29 Sep 2026, v2 6 Oct 2026).** Source: [abs](https://arxiv.org/abs/2609.38005), [HTML](https://arxiv.org/html/2609.38005).
  - *Setup.* The model reports a belief p̂ and an action â. The true posterior is p*. Expected loss is L(a, p) = p·ℓ(a,1) + (1−p)·ℓ(a,0). Three actions are compared: the true optimum a* = argmin L(·, p*), the belief-implied action a_p̂ = argmin L(·, p̂), and the reported action â.
  - *Total regret.* R_total = L(â, p*) − L(a*, p*).
  - *Belief loss.* R_belief = L(a_p̂, p*) − L(a*, p*).
  - *Optimization residual.* R_opt = L(â, p*) − L(a_p̂, p*). It is signed and can be negative.
  - *Additivity and normalization.* The three terms add up exactly. All are normalized by the loss range M(ℓ): R_total and R_belief lie in [0,1], and R_opt in [−1,1].
  - *Belief scoring.* Beliefs are elicited with a quadratic (Brier-type) score; the RL belief reward is 1 − (p̂ − p*)².
  - *Statistical reporting.* Intervention effects are mean differences with 95% bootstrap CIs, plus paired bootstrap intervals for the generalization study.
  - *Key finding.* Improving one component (belief or decision) redistributes regret, and gains do not necessarily transfer. Decision-only training cut total regret by about 0.18 on HailFinder and SimSUM, with only small belief-loss changes (−0.020 and −0.035).
- **ProbabilityBench (Dai, Tang, Futami & Ishida; arXiv 2610.17016, 12 Oct 2026).**
  - Real data has only one observed label per instance, so exact instance-level probabilities are unavailable. The benchmark builds explicit data-generating processes, analytically computes exact class probabilities and the Bayes error, and renders the cases as natural-language memos.
  - It claims a theoretical guarantee that the text rendering preserves the generative probabilities.
  - Metrics: KL between reported and exact probabilities; it also benchmarks the calibration metrics (ECE-type) and Bayes-error estimators themselves against the known truth.
  - Domains: peer review, covert information transfer, credit risk. 16 models evaluated.
  - The abstract does not confirm a code release.
  - Source: [arXiv 2610.17016](https://arxiv.org/abs/2610.17016).
- **Large Language Newsvendor (arXiv 2512.12552).** Scores LLM orders against the known-distribution optimum, the critical fractile F^{-1}(c_u/(c_u+c_o)). It reports mean-anchoring, i.e. orders cluster near mean demand. This is a clean "ex-ante optimal under a known distribution" metric. Source: [arXiv 2512.12552](https://arxiv.org/abs/2512.12552) (from search snippet and secondary review; full text not read).
- **DeLLMa's normalized utility (realized utility of the chosen action ÷ the best realized utility).** This is a realized-outcome metric, not an ex-ante one. Source: [DeLLMa](https://arxiv.org/html/2402.02392).

### Inferences
- **Metric hierarchy for DeLLMa-style tasks.**
  1. **Ex-ante normalized regret**: (EU(a*) − EU(â)) / (EU(a*) − EU(a_worst)) under the true distribution. Needs a known or simulated distribution (Q3).
  2. **Realized normalized regret**: (u(a*_realized) − u(â)) / range. Available now. Continuous, so it is less brittle than 0/1 accuracy, but it still uses one draw.
  3. **Accuracy** (top-1 match with the realized best). Report it but de-emphasize it.
  4. **Rank metrics** over the 7 items: Kendall τ, weighted τ, or NDCG of the method's expected-utility ranking against the realized (or true expected) ranking. These are less sensitive to a single top swap and directly diagnose the pairwise structure from Q1.
- **Mapping the Sun et al. decomposition onto DeLLMa.**
  - "Belief" = the distribution over latent state factors (verbal → numeric).
  - "Utility" = the Bradley-Terry utility fitted from pairwise rankings.
  - "Action" = argmax expected utility.
  - With a known true factor distribution p* and a known true utility u*, three ingredients can be compared: (i) the method's beliefs p̂, (ii) the method's utility û, (iii) the final action.
  - This gives a three-way decomposition:
    - **Forecast regret**: EU*(argmax E_{p̂}[u*]) − EU*(a*), i.e. a perfect utility with the method's beliefs.
    - **Utility-elicitation regret**: EU*(argmax E_{p*}[û]) − EU*(a*), i.e. perfect beliefs with the method's utility.
    - **Interaction/residual.** Unlike the two-term version, a three-term split is not uniquely additive: the order of substitution matters, as in Shapley-style attribution. Report both orders, or use Shapley averaging.
- **Scoring the forecast step.**
  - Map the verbal probabilities ("very likely" … "very unlikely") to numbers with a fixed mapping. Then score against the realized factor values with log score and Brier score (proper scoring rules), plus ECE.
  - With only one realization per factor, ECE over a handful of factors is very noisy. It only becomes meaningful when pooled over many factors and worlds, or computed against the known p* (KL) in the synthetic setting, which is the ProbabilityBench idea.
- **Good decision vs good outcome.** With a known distribution, a method can be ex-ante optimal and still "wrong" on the realized draw. This happens with probability 1 − P(a* is the realized best), which can be large when the top items have overlapping outcome distributions (e.g. Stocks over a one-month horizon). Reporting P(realized-best = a*) under the true model measures how noisy realized accuracy is as a proxy.

### Gaps
- Not fetched: Gneiting & Raftery (2007), "Strictly Proper Scoring Rules, Prediction, and Estimation" (JASA). It is cited by Sun et al. as the scoring-rule foundation.
- No source found that evaluates the utility-elicitation (Bradley-Terry from LLM rankings) step against a known true utility. This appears to be an open gap and a possible contribution.
- No established standard was found for mapping verbal probabilities to numbers in LLM evaluation, beyond QUITE's use of WEP (words of estimative probability, below).

## Q3. Synthetic / semi-synthetic benchmark designs with known ground-truth distributions

### Takeaway
Two patterns are well established. (1) **Generative-model-first**: specify a hidden probabilistic model (a Bayesian network, a linear-in-features probability, a demand distribution), compute the exact posterior and the exact EU-optimal action, then render text that is consistent with the model. Examples: ProbabilityBench, Sun et al., BLInD, QUITE, newsvendor. (2) **Many realizations of a real domain**: rolling time windows. For DeLLMa, a "procedurally generated DeLLMa" can combine both. A hidden factor model (weather, demand, policy shocks → price × yield per product) generates many worlds. An LLM- or template-written report describes each world's evidence. Ground truth is the exact expected utility per action and per world.

### Cited Findings
- **Sun et al. 2026: synthetic generative model.** Source: [HTML](https://arxiv.org/html/2609.38005).
  - k binary features (k ∈ {0,1,3,5}). P(Y=1 | x) = q_{T(x)}, a linear function of the feature count T(x) = Σx_j. Parameters are tuned so the target p* ∈ {1/50, …, 49/50}.
  - The in-context observations are constructed so that their empirical conditional frequencies exactly equal q_t, with 50 observations per count value. This makes "the true posterior" unambiguous given the evidence.
  - There are nine threshold losses with c_FP + c_FN = 10 and τ ∈ {0.1, …, 0.9}.
  - Semi-synthetic extensions use Bayesian networks: HailFinder (Abramson et al. 1996) and the SimSUM clinical simulator (Rabaey et al. 2025).
  - Splits: 1,000 synthetic cases (700/100/200); HailFinder 3,000/300/500; SimSUM 2,211/300/500.
- **ProbabilityBench 2026.** Explicit DGP per environment → exact class probabilities and Bayes error → rendering as natural-language memos, with a claimed guarantee that the probabilities are preserved. Source: [arXiv 2610.17016](https://arxiv.org/abs/2610.17016).
- **BLInD (Nafar, Venable & Kordjamshidi; arXiv 2402.09614).** Bayesian Linguistic Inference Dataset. Template text describes Bayesian networks with up to 10 interconnected binary random variables, plus a probabilistic query. LLMs struggle. Mapping the problem to Python code, inference algorithms or ProbLog improves performance. Code: github.com/HLR/BLInD. Source: [arXiv 2402.09614](https://arxiv.org/html/2402.09614v2).
- **QUITE (Schrader, Lange, Razniewski & Friedrich; EMNLP 2024; arXiv 2410.10449).** Real-world Bayesian reasoning scenarios with categorical variables and complex relationships. Uncertainty is expressed with WEP (words of estimative probability), and LLMs verbalize the scenarios in a more varied style. Code: github.com/boschresearch/quite-emnlp24. Source: [arXiv 2410.10449](https://arxiv.org/pdf/2410.10449).
- **Newsvendor / inventory.** All three use a known demand distribution, so the exact optimum is computable.
  - *Large Language Newsvendor* (arXiv 2512.12552): 15 rounds; GPT-4, GPT-4o, LLaMA-8B; benchmark = critical fractile. [Link](https://arxiv.org/abs/2512.12552)
  - *AIM-Bench* (arXiv 2508.11416): 20-round newsvendor; decision biases such as framing and risk preference. [Link](https://arxiv.org/pdf/2508.11416)
  - *InventoryBench* (arXiv 2602.12631): 1,320 multi-period instances; OR-augmented LLMs beat either OR or the LLM alone. [Link](https://arxiv.org/html/2602.12631v1)
  - These come from search snippets and a secondary review; the full texts were not read.
- **Lottery / gamble choice with explicit probabilities.**
  - *Risk Profiling and Modulation for LLMs* (arXiv 2509.23058) builds lottery pairs with equal expected value but different variance (isolating risk preference), and pairs with a minimum expected-value gap. [Link](https://arxiv.org/pdf/2509.23058)
  - *STEER* (arXiv 2402.09552) tests economic rationality: vNM axioms and expected-utility computation, i.e. "select the prospect with the highest expected utility". [Link](https://arxiv.org/pdf/2402.09552)
  - These come from search snippets.
- **Bayesian teaching (Qiu, Sha, Allen, Kim, Linzen & van Steenkiste; arXiv 2503.17523; Nature Communications, 7 Jan 2026, DOI 10.1038/s41467-025-67998-6).** LLMs do not update beliefs as the Bayesian model predicts, and their predictions do not improve as expected with more information. Fine-tuning them to mimic a normative Bayesian assistant fixes this and generalizes to new tasks. Here the known ground truth is the normative Bayesian model's prediction. Source: [arXiv 2503.17523](https://arxiv.org/abs/2503.17523v3).
- **OpenEstimate (arXiv 2510.15096).** Real tabular data where the ground truth is only an observed value. It measures estimation accuracy and calibration, not exact optimal decisions. It is a counterexample design, showing what one loses without a known DGP. Source: [arXiv 2510.15096](https://arxiv.org/html/2510.15096).

### Inferences
A proposed "Synthetic DeLLMa" design:

1. **Hidden world model.**
   - About 4–6 latent factors F per world (e.g. drought severity, export demand, pest outbreak, interest-rate change), with a known prior P(F) or a small Bayesian network.
   - Per-product outcome: u_i = price_i(F) × yield_i(F) + ε_i, with known coefficients and noise.
   - Sample the coefficients per world, so that different worlds have different optimal products.
2. **Evidence and text.**
   - Draw the evidence E (signals about the factors) from P(E | F).
   - Render E as a USDA-style report with an LLM or templates, keeping the probabilistic content fixed (ProbabilityBench claims a guarantee of this kind).
   - Exact posterior P(F | E) by enumeration, since the factors are discrete and few.
   - EU*(a) = E_{F|E}[u_a] by Monte Carlo or exactly. Then a* = argmax EU*.
3. **Instances and clusters.**
   - Generate W worlds (e.g. 100–300) × subsets of actions. Use a few subsets per world instead of the full power set, to reduce dependence.
   - Cluster SEs by world (Miller's Eq. 4), with a paired method comparison per world.
4. **Per-component metrics.**
   - Belief: KL(P(F|E) ‖ method's factor distribution) and Brier score. This needs the method's latent factors aligned to the true ones: either give the factor names, or score factor discovery separately.
   - Utility: Kendall τ between the Bradley-Terry utility and the true u over the sampled state-action pairs; plus utility-elicitation regret.
   - Action: ex-ante normalized regret; the Sun et al. decomposition.
5. **Difficulty knobs.**
   - Gap between EU(a*) and EU(a_2nd), which controls how hard the problem is.
   - Outcome variance, which sets P(realized best = a*), i.e. how noisy realized accuracy is.
   - Number of actions; evidence informativeness; distractor text.
6. **Contamination-free by construction.** Product names can be fictional, so the model cannot recall real 2021 prices or December 2023 returns. This is a real concern for the current DeLLMa data if the model's cutoff postdates them.
7. **Semi-synthetic variant (lower effort).** Keep the real Agriculture and Stocks contexts, but evaluate on many real realizations:
   - Stocks: many one-month windows across tickers and years. Then estimate an empirical "true" distribution, e.g. from a bootstrap of historical monthly returns, as a pseudo-ex-ante reference.
   - Agriculture: multiple USDA report years.
   - This fixes the n = 1-world problem, but it does not give an exact ex-ante optimum.
8. **Cross-check against simple baselines.** Run the same LLM pipeline with oracle beliefs (the true P(F|E) injected) and with an oracle utility. This directly isolates where CoT-Jev helps or hurts, e.g. whether the +24 on Agriculture comes from the forecast step or the ranking step.

### Gaps
- No public "procedurally generated DeLLMa" benchmark was found. Sun et al. and ProbabilityBench are the closest designs, but they use binary or classification outcomes, not choosing among K actions with product utilities.
- Not read: ProbabilityBench's text-rendering guarantee mechanism and its code availability.
- Unresolved: whether an LLM-generated report faithfully encodes the intended evidence strength without leaking extra cues. This is a known risk; one would need a verification step, e.g. a second model extracting the probabilities back out.

## Q4. Existing LLM decision-making benchmarks in stochastic environments, and which fit DeLLMa's one-shot discrete-action format

### Takeaway
Most "LLM agents under uncertainty" benchmarks are sequential: bandits, online learning, games. They measure cumulative regret and exploration, not one-shot belief→utility→action quality. The best fits for DeLLMa's one-shot, discrete-action, text-context format are the generative-model-first decision benchmarks: Sun et al. 2026, ProbabilityBench, BLInD and QUITE (beliefs only), and lottery or one-period newsvendor tasks. Bandit suites can be adapted by turning a fixed history into a one-shot "which arm next/best?" decision with a known posterior.

### Cited Findings
- **Krishnamurthy, Harris, Foster, Zhang & Slivkins, "Can Large Language Models Explore In-Context?" (NeurIPS 2024; arXiv 2403.15371).**
  - Setup: GPT-3.5, GPT-4 and Llama2 in multi-armed bandits, with the environment and history entirely in-context, compared against UCB and Thompson Sampling.
  - Finding: only GPT-4 with CoT plus an externally summarized history (sufficient statistics) explored robustly. A later version (v3) is more optimistic, given careful prompt design.
  - Source: [arXiv 2403.15371](https://arxiv.org/html/2403.15371v3), [MSR page](https://www.microsoft.com/en-us/research/publication/can-large-language-models-explore-in-context/).
- **Nie et al., "EVOLvE: Evaluating and Optimizing LLMs for Exploration" (arXiv 2410.06238, Oct 2024), introducing BanditBench.**
  - Multi-armed and contextual bandits; inference-time UCB support; distillation from UCB trajectories. Smaller fine-tuned models outperform larger ones. Exploration efficiency is measured by fitting a parametric function to cumulative regret.
  - Code: github.com/allenanie/EVOLvE; `pip install banditbench`. The PyPI descriptions are inconsistent.
  - Sources: [arXiv PDF](https://arxiv.org/pdf/2410.06238), [PyPI](https://pypi.org/project/banditbench/0.0.7/).
- **Park, Liu, Ozdaglar & Zhang, "Do LLM Agents Have Regret? A Case Study in Online Learning and Games" (arXiv 2403.16843; ICLR 2025).**
  - Regret is the metric. LLMs achieve sublinear regret in non-stochastic online learning, but GPT-4 fails to be no-regret in simple cases.
  - Proposes an unsupervised "regret-loss" that needs no optimal-action labels.
  - Sources: [arXiv 2403.16843](https://arxiv.org/html/2403.16843v5), [ICLR 2025](https://mlanthology.org/iclr/2025/park2025iclr-llm/).
- **BALROG (Paglieri et al., ICLR 2025; arXiv 2411.13543).** BabyAI, Crafter, TextWorld, Baba Is AI, MiniHack, NetHack. All are procedurally generated, which limits memorization. Long-horizon agentic play, not one-shot decisions. Source: [arXiv 2411.13543](https://arxiv.org/html/2411.13543v1).
- **LMRL-Gym (Abdulhai et al., arXiv 2311.18232).** 8 multi-turn language RL tasks (dialogue, text games) with offline datasets and simulators. Source: [arXiv 2311.18232](https://arxiv.org/pdf/2311.18232).
- **One-shot, known-distribution designs.** Sun et al. 2026 (binary action, threshold loss, exact posterior) — [arXiv 2609.38005](https://arxiv.org/html/2609.38005). ProbabilityBench (exact class probabilities) — [arXiv 2610.17016](https://arxiv.org/abs/2610.17016). Sun et al. also cite related belief-action consistency work: Pal et al. 2025; Yamin et al. 2026a/b; Smolin & Wilder 2026. These are listed in its related work and were not verified individually.
- **Revealed-preference framing (arXiv 2605.08556).** The normative benchmark is to pick the action with the lowest expected loss under one's beliefs. The same choice can be explained by different (utility, belief) combinations, so beliefs must be known to recover utilities. This is directly relevant to separating DeLLMa's forecast and utility steps. Source: [arXiv 2605.08556](https://arxiv.org/pdf/2605.08556) (from search snippet).

### Inferences
- **Fit to DeLLMa's format** (one decision, K discrete actions, rich text context, latent states):
  - **Best fit:** a Synthetic DeLLMa (Q3) built on the Sun et al. and ProbabilityBench methodology, extended from binary to K-ary actions with product-specific utilities.
  - **Good component tests:**
    - BLInD and QUITE test the forecast/belief step. Feed their networks as "latent factors" and score the LLM's verbal probabilities against the exact posteriors.
    - Lotteries with explicit probabilities test the utility and argmax step in isolation (EU computation when beliefs are given).
    - A one-period newsvendor with a known demand distribution is a discrete-action decision if order quantities are discretized.
  - **Needs adaptation:** bandit suites (BanditBench, Krishnamurthy). Freeze a history, then ask for a single choice of the arm with the highest posterior mean, or the Bayes-optimal arm under a given utility. That gives a one-shot decision with an exact posterior.
  - **Poor fit:** BALROG, LMRL-Gym and TextArena. They are long-horizon and multi-turn, so the decision-quality signal is confounded by planning and perception.
- **Adaptation checklist for any of these to match DeLLMa.**
  - (a) Present the context as unstructured text, not tables, to keep the LLM's factor-enumeration step meaningful.
  - (b) Expose a discrete action set of size 2–7.
  - (c) Supply a utility in natural-language form ("profit = price × yield") so that DeLLMa's pairwise ranking step has something to elicit.
  - (d) Keep the hidden DGP, to compute EU*(a) and P(F|E).
  - (e) Generate many independent worlds and cluster by world.
- **Power for the paired comparison.** Plug ω² estimated from pilot runs into Miller's formula. For example, if the per-world normalized-regret difference has SD ≈ 0.3, detecting δ = 0.05 at 80% power needs n ≈ (2.8² × 0.09)/0.0025 ≈ 282 worlds. This is illustrative arithmetic and should be recomputed from pilot data.

### Gaps
- TextArena: no source retrieved in this session, so it is not characterized.
- Not checked: whether any of BLInD, QUITE or BanditBench already ships a one-shot "choose an action" variant with utilities.
- Not read beyond snippets: the full texts of AIM-Bench, InventoryBench, Large Language Newsvendor, STEER and Risk Profiling. Their exact metrics (e.g. whether they report regret against the closed-form optimum per instance, with CIs) are unverified.
- Not checked: whether DeLLMa's authors released code for "normalized utility" or calibration; the definitions were not confirmed from the text.
