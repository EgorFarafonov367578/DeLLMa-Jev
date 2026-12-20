# DeLLMa follow-ups and benchmarks for LLM decision-making under uncertainty (DUU)

Scope: work from 2023 to 2026 that cites or extends DeLLMa (arXiv 2402.02392, ICLR 2025), plus benchmarks that test LLM decisions under uncertainty against a ground truth. The aim is to find a replacement or supplement for DeLLMa Agriculture/Stocks, where all 120 instances per domain share one realized world. Research date: 2026-11-01. Each source is tagged by how deeply it was checked: [abstract] means only the arXiv abstract was read, [full] means the HTML full text was read via fetch, [snippet] means the claim comes from search-result summaries only.

## Q1. Which papers cite or extend DeLLMa, and did any release new datasets or domains?

### Takeaway
Only two citing papers reuse or extend DeLLMa's evaluation. DecisionFlow (EMNLP 2025 Findings) re-uses DeLLMa Agriculture/Stocks as-is. DeFine (ACL 2025 Findings) builds a new, much larger earnings-call dataset with realized outcomes: 11,950 transcripts, a 2024 post-cutoff test set of 587, and DeLLMa as a baseline. That dataset is the closest existing thing to "DeLLMa with many independent outcomes", but I found no public release. No paper was found that releases an extended version of the DeLLMa Agriculture or Stocks data (more years, more products).

### Cited Findings
- Semantic Scholar's citation API (queried 2026-11-01) lists only **33 citing papers** for arXiv:2402.02392. Google Scholar likely shows more; it was not checked because the S2 search endpoint returned HTTP 429 on follow-up queries. Notable citers: DecisionFlow, DeFine (found via search, not in the S2 list), PlanU, BIRD (2404.12494), Personalized Decision Modeling/ATHENA (2511.02194), Classical AI vs LLMs for health-insurance decision-maker alignment (2510.06093), "Reasoning Under Uncertainty: probabilistic reasoning of LLMs" (2509.10739), LLM-guided hub capacity planning (2607.03651), RouteCast (2607.10972), MoBayes (2604.20022), Game-theoretic LLM negotiation workflow (2411.05990), and two LLM-for-OR surveys (2509.18180 among them) — [Semantic Scholar API](https://api.semanticscholar.org/graph/v1/paper/arXiv:2402.02392/citations)
- **DecisionFlow** (Chen et al., UIUC; EMNLP 2025 Findings) evaluates on Medical Triage Alignment (MTA) and on DeLLMa (agriculture + stocks). It builds a structured action/attribute/constraint space and infers a latent utility. It claims "up to 30% accuracy gains over strong prompting baselines". Code and data: github.com/xiusic/DecisionFlow, which re-packages the DeLLMa data rather than extending it — [arXiv 2505.21397](https://arxiv.org/abs/2505.21397) [abstract]; [GitHub README](https://github.com/xiusic/DecisionFlow)
- A third-party review says DecisionFlow beats DeLLMa-Pairs/Top1 on DeLLMa-Agriculture and DeLLMa-Stock with Qwen2.5-7B/14B, Llama-3.1-8B, GPT-4 and GPT-4o. Per-domain numbers not verified — [themoonlight review](https://www.themoonlight.io/en/review/decisionflow-advancing-large-language-model-as-principled-decision-maker) [snippet]
- **DeFine** (Hu et al., ACL 2025 Findings, arXiv 2410.01772) — [full]:
  - 11,950 earnings-call transcripts from 869 companies (S&P 500 + NASDAQ 500), 2017–2024. Transcripts come from Motley Fool, prices from yfinance, revenue and EPS from Alpha Vantage. About 10,187 tokens per transcript.
  - Test set: the 587 most recent transcripts, all from 2024, which the authors describe as post-pretraining-cutoff for their models.
  - Action set: 5 ratings (strong buy / buy / hold / sell / strong sell). Ground truth is the realized price change on day 30 after the call, with thresholds at ±2% and ±5%. Test label distribution: SB 34%, B 15%, H 21%, S 9%, SS 21%.
  - Results with GPT-4o: DeLLMa F1 16.68 / acc 22.35, while the random baseline gets F1 18.00 / acc 19.11. DeFine gets F1 23.73 / acc 29.64.
  - Inconsistency: DeLLMa accuracy is 22.35 in Table 3 and 22.53 in Table 7.
  - Each transcript is turned into 15 LLM-extracted factors with probabilistic profiles. Analogous past cases are found via KL divergence, and Bradley-Terry is used.
  - The paper states no dataset or code release.
  - Source: [arXiv HTML 2410.01772v2](https://arxiv.org/html/2410.01772v2); [ACL Anthology](https://aclanthology.org/2025.findings-acl.238/)
- **PlanU** (2510.18442) cites DeLLMa as an approach that forecasts probabilities of unknown variables but "not designed for multi-step reasoning tasks that require interaction with the environment". PlanU uses MCTS with quantile returns in stochastic environments and has no realized-world text dataset — [arXiv 2510.18442](https://arxiv.org/abs/2510.18442) [abstract]
- **ATHENA / Personalized Decision Modeling** (2511.02194) uses real-world travel-mode and vaccine-choice datasets. Ground truth is individual human choice, a prediction-of-human-choice task rather than outcome-optimal decisions — [arXiv 2511.02194](https://arxiv.org/abs/2511.02194) [abstract]
- **Classical AI vs LLMs for health-insurance DMA** (2510.06093) uses a health-insurance decision dataset annotated for three target decision-makers with risk tolerance 0.0/0.5/1.0. Ground truth is an attribute-aligned human label, not a realized outcome — [arXiv 2510.06093](https://arxiv.org/abs/2510.06093) [abstract]
- **LLM-guided hub capacity planning** (2607.03651) uses a 13-hub freight network in the southeastern US with textual business inputs. The LLM reaches a 2.8% optimality gap against a "hidden ground-truth", versus 11.0% for optimization without text. It is a single network and a continuous decision — [arXiv 2607.03651](https://arxiv.org/abs/2607.03651) [abstract]
- **RouteCast** (2607.10972) evaluates under delayed ground truth: 21 binary venture outcomes (6 positive, 15 negative). It explicitly flags "recognition- or outcome-related leakage risk" for identity-exposed LLM judges. Too small to use as a benchmark — [arXiv 2607.10972](https://arxiv.org/abs/2607.10972) [abstract]

### Inferences
- DeFine's construction recipe can be reproduced: public earnings-call transcripts, yfinance prices, a fixed horizon and binned returns. It yields thousands of instances with independent realized outcomes, one per company-quarter. It can be leakage-controlled by keeping only calls after the model's cutoff (for deepseek-v4-flash that likely means 2025–2026 calls; check the model's actual cutoff). Expected adaptation effort is medium: data scraping and licensing are the main cost, and the DeLLMa pipeline maps directly (Goal = rate the stock; Actions = 5 ratings; States = return buckets; utility can be fixed or elicited).
- The DeFine numbers show DeLLMa near random on a realized-outcome task (F1 16.7 vs random 18.0). They are independent evidence that DeLLMa's Stocks gains may not hold up on many independent outcomes. This is useful context for the user's contradictory results.
- No one has released "Agriculture 2019–2024" or similar. Extending Agriculture to other USDA report years would add one realized world per year, and is still few outcomes. This is an inference; I did not check USDA data availability in this session.

### Gaps
- Google Scholar citation count and list not checked (rate limits / no scraping). Some citers that release datasets may be missing from S2.
- Could not confirm whether DeFine code or data was released later (no URL in the paper).
- OpenReview reviews of DeLLMa (ICLR 2025) were not read. They might discuss the single-world limitation.

## Q2. Benchmarks of LLM economic rationality and decision theory (normative ground truth)

### Takeaway
Many benchmarks test whether LLM choices conform to decision-theoretic norms (EU axioms, risk and loss aversion, EV maximization). Their ground truth is a normative optimum or a human label, not a realized outcome. They suit testing DeLLMa's utility and argmax stage, not its forecasting stage.

### Cited Findings
- **STEER** (Raman, Lundy, Amouyal, Levine, Leyton-Brown, Tennenholtz; ICML 2024, PMLR 235:42026–42047): 64 "elements of economic rationality" in multiple-choice format, with a public results site steer-benchmark.cs.ubc.ca and an "extensible codebase". Models under about 40B parameters did not reliably beat random. I found no GitHub or HF link — [PMLR](https://proceedings.mlr.press/v235/raman24b.html); [arXiv 2402.09552](https://export.arxiv.org/pdf/2402.09552) [snippet]
- **STEER-ME** (NeurIPS 2025 D&B): 58 microeconomic (supply and demand) elements, up to 10 domains, 5 perspectives and 3 types each. Questions are generated by "auto-STEER" from handwritten templates, which mitigates contamination. 27 LLMs evaluated — [arXiv 2502.13119](https://arxiv.org/abs/2502.13119) [abstract]; [NeurIPS poster](https://neurips.cc/virtual/2025/poster/121497)
- **Decision-Making Behavior Evaluation Framework under Uncertain Context** (Jia et al., NeurIPS 2024): three multiple-choice-list experiment series that elicit risk preference, probability weighting and loss aversion (prospect-theory parameters). Models tested: GPT-4-Turbo, Claude-3-Opus, Gemini-1.0-pro. Findings: human-like risk and loss aversion and overweighting of small probabilities; demographic framing changes risk attitudes — [arXiv 2406.05972](https://arxiv.org/abs/2406.05972) [snippet]
- **LLM economicus?** (Ross, Kim, Lo; COLM 2024): uses utility theory to test inequity aversion, risk and loss aversion, and time discounting against perfect rationality and human behavior. Finding: LLMs are "neither fully like humans nor fully like the rational agent" and inconsistent across settings — [arXiv 2408.02784](https://arxiv.org/abs/2408.02784) [snippet]
- **Expected Utility violations in ChatGPT, Claude, DeepSeek** (Group Decision and Negotiation, 2026): EUT-based tasks. Departures from EU are "systematic, repeatable, and strongly model-specific" — [Springer](https://link.springer.com/article/10.1007/s10726-026-10006-z) [snippet]
- Lottery-choice studies:
  - In arXiv 2406.17055, GPT-4o, GPT-4 Turbo, Llama-3 and Claude 3 Opus choices correlate >0.94 with an EV model versus 0.48 for humans.
  - choices13k (Peterson et al. 2021) is two-lottery human choice data, reused in SimBench (2510.17516).
  - arXiv 2509.23058 builds lottery sets with equal and with differing EVs.
  - arXiv 2602.15173 is a two-option risky-choice benchmark of 20 LLMs against an EV maximizer.
  - Source: [SimBench](https://arxiv.org/pdf/2510.17516); [2406.17055](https://web3.arxiv.org/pdf/2406.17055); [2509.23058](https://arxiv.org/pdf/2509.23058); [2602.15173](https://arxiv.org/pdf/2602.15173) [snippet]
- **RiskEval** ("Are LLM Decisions Faithful to Verbal Confidence?", 2601.07767): answer-or-abstain under varying error penalties. Even when abstention is mathematically optimal, models "almost never abstain, resulting in utility collapse". Ground truth is the known optimal policy given confidence and penalty — [arXiv 2601.07767](https://arxiv.org/abs/2601.07767) [abstract]
- **BAS** (Behavioral Alignment Score, 2604.03216): a decision-theoretic answer-or-abstain utility aggregated over risk thresholds. Truthful confidence uniquely maximizes expected BAS — [arXiv 2604.03216](https://arxiv.org/abs/2604.03216) [abstract]

### Inferences
- These benchmarks have discrete actions and known normative answers, but little or no "context to reason over". The probabilities are given explicitly, so DeLLMa's state enumeration and forecasting stages are bypassed. Low adaptation effort, but they only test a consistent utility plus the argmax step.
- A RiskEval/BAS-style abstention penalty is an easy add-on for any QA dataset. It makes the utility known and lets DeLLMa's forecast (confidence) and decision stages be checked separately.

### Gaps
- Instance counts and licenses for STEER, the Jia et al. framework, and LLM economicus were not verified. Only snippets or abstracts were read.
- I did not find a benchmark literally named "DecisionBench" for DUU.

## Q3. Benchmarks with many independent realized outcomes (forecasting / finance / markets), and how they map to DeLLMa

### Takeaway
The strongest candidates for "many independent realized worlds, leakage-controlled" are forecasting benchmarks built on prediction markets: Prophet Arena, KalshiBench, ForecastBench, FutureX. Prophet Arena already wraps forecasts in a betting decision with known payoffs. For DeLLMa-style "choose 1 of k" with textual context, DeFine-style earnings calls and StockBench-style post-cutoff trading windows are the finance options.

### Cited Findings
- **Prophet Arena** (ICLR 2026, arXiv 2510.17638) — [full, first 100k chars]:
  - 1,367 resolved Kalshi events comprising 72,136 markets, resolved before 2025-10-11. A live pipeline keeps collecting.
  - A 100-event subset is on HF: prophetarena/Prophet-Arena-Subset-100. No data license is stated, the full set has no stated public release, and CC BY 4.0 applies to the paper.
  - Models output a probability p plus a rationale.
  - Decision metric "Average Return": $1 per market; buy Yes if p/q_yes ≥ (1−p)/q_no, else No. Market baseline 0.899 (±0.043); best model GPT-5 (reasoning) 0.943, below break-even 1.0.
  - Source: [arXiv HTML](https://arxiv.org/html/2510.17638v2); [HF subset](https://huggingface.co/datasets/prophetarena/Prophet-Arena-Subset-100)
- **"When do prophets profit in prediction markets?"** (2607.06166): on thousands of AI forecasts (Prophet Arena data), only "proper betting" derived from a proper scoring rule reliably converts accuracy into profit. Kelly-style heuristics do not. Includes a month-long live Kalshi pilot — [arXiv 2607.06166](https://arxiv.org/abs/2607.06166) [abstract]
- **KalshiBench** (Nel, arXiv 2512.16030): 1,531 cleaned, deduplicated Kalshi questions (Sep 2021 – Nov 2025, 16 categories, 42/58 yes/no). The evaluation uses 300 questions resolving after 2025-10-01 (seed 42) to post-date training cutoffs. A secondary source reports best ECE 0.120 and Brier 0.227, unverified. The dataset is reportedly open — [arXiv 2512.16030](https://arxiv.org/html/2512.16030v1) [snippet]
- **ForecastBench** (Karger et al., ICLR 2025): a dynamic set of 1,000 auto-generated questions from 9 sources, refreshed regularly. It contains only questions with no known answer at submission time, so leakage is avoided by construction. Human/LLM comparison on N=200; experts beat the best LLM (p<0.001). Leaderboard at forecastbench.org — [arXiv 2409.19839](https://arxiv.org/abs/2409.19839) [abstract]
- **FutureX** (ICLR 2026, arXiv 2508.11987): a live future-prediction benchmark for agents with daily updates. Questions come from 128 websites (one later summary says 195; versions differ). 25 models evaluated across 4 difficulty tiers. The authors argue that prospective evaluation is the only sound way, because historical backtests suffer "retrieval contamination" — [arXiv 2508.11987](https://arxiv.org/abs/2508.11987) [abstract]
- **StockBench** (Chen et al., arXiv 2510.02209): multi-month daily buy/sell/hold trading over 2025-03-03 to 2025-06-30 (82 trading days), with prices, fundamentals and news as input. Designed as post-cutoff and "continuously updated". Most LLMs fail to beat buy-and-hold. It is a single market path, so like DeLLMa Stocks it has one realized world per window — [arXiv 2510.02209](https://arxiv.org/abs/2510.02209) [abstract]; [alphaxiv](https://alphaxiv.org/abs/2510.02209) [snippet]
- **DeFine earnings calls**: see Q1. 587 independent 2024 test outcomes with 5 discrete actions; not released — [arXiv HTML 2410.01772v2](https://arxiv.org/html/2410.01772v2)
- **LLM BO in biochemical domains** (2609.33061): 7 combinatorial datasets (protein engineering, reactions, molecules, peptides, catalysis), sequential decisions against statistical baselines, with belief/action diagnostics. "No configuration tested decisively beats a mean statistical baseline" — [arXiv 2609.33061](https://arxiv.org/abs/2609.33061) [abstract]

### Inferences
- **Prophet Arena / KalshiBench → DeLLMa mapping (low–medium effort):**
  - Goal: maximize return from $1. Actions: {buy Yes, buy No, abstain} per market, or "pick the best of k markets/outcomes within one event" (multi-outcome Kalshi events map naturally to discrete action sets).
  - Context: the event description plus retrieved news. States: event outcomes.
  - Utility is known exactly from prices, so it is a clean test of DeLLMa's forecasting stage plus EU argmax. The elicited utility can also be compared against the true payoff.
  - Each event is an independent realized world, and post-cutoff filtering is easy (resolution date).
  - Caveat: realized outcomes are binary and noisy per event, so hundreds of events are needed. Prophet Arena's 1,367 events or KalshiBench's 1,531 questions are enough.
- **ForecastBench/FutureX** are forecast-only. To turn them into decision tasks, payoffs must be attached (market prices or synthetic costs). FutureX is agent and search oriented, which raises cost.
- **StockBench** shares DeLLMa Stocks' single-path problem. It is not a fix for the user's noise issue unless many disjoint windows or universes are constructed.
- **Earnings-call or 8-K style datasets** (DeFine recipe) best preserve DeLLMa's "rich textual report → discrete choice" flavour, with thousands of independent outcomes. A "choose 1 of k companies reporting in the same week" variant keeps DeLLMa's exact action format, with an independent realized world per instance group.

### Gaps
- Full Prophet Arena dataset availability, license and any per-market news context were not verified past the first 100k characters of the paper.
- KalshiBench repo URL and license not verified.
- Current ForecastBench resolved-question count not checked.

## Q4. Benchmarks with a known-optimal action under a specified probabilistic model (component-wise checking)

### Takeaway
For checking DeLLMa stage by stage (beliefs vs. decision), the best fit is the 2026 decision-theoretic diagnostic benchmark (arXiv 2609.38005). It decomposes regret into belief loss and optimization residual against a known Bayes posterior. Bayesian-reasoning QA (BLInD, QUITE) checks only the belief stage. Newsvendor/OR benchmarks (AIM-Bench, InventoryBench) and clinical cost-threshold tasks give closed-form optimal actions.

### Cited Findings
- **Diagnosing and Improving Probabilistic Reasoning in LLMs** (arXiv 2609.38005v2) — [full]:
  - Binary-feature labeled examples plus a test case; binary action.
  - True posterior q_t = β0 + β1·t (t = number of active features).
  - Decisions are elicited under 9 threshold losses (FP+FN costs sum to 10, τ = 0.1–0.9). Beliefs are elicited via a quadratic scoring rule.
  - Metrics: normalized total regret = belief loss + optimization residual.
  - Instances: diagnosis set of 49 target probabilities × 5 shuffles per feature size d ∈ {0,1,3,5}; RL set of 1,000 cases (700/100/200).
  - Models tested include GPT-5.5, Gemini 3.x, Claude Sonnet 4.6 and Qwen 3.6. With more features, belief loss dominates regret.
  - Code "will be available on GitHub" (no URL).
  - Source: [arXiv HTML 2609.38005v2](https://arxiv.org/html/2609.38005v2)
- **BLInD** (Nafar, Venable, Kordjamshidi; AAAI 2025): template-based Bayesian-network text problems with up to 10 interconnected random variables. Answers are exact probabilities. Tested strategies include mapping to Python, inference algorithms and ProbLog — [arXiv 2402.09614](https://arxiv.org/abs/2402.09614) [abstract]; [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/34674)
- **QUITE** (Schrader et al., EMNLP 2024 main): real-world Bayesian scenarios with categorical variables. Premises are numeric or verbal (WEP). Answer is a probability; reasoning types are causal, evidential and explaining-away. Logic-based models beat out-of-the-box LLMs. Released on GitHub — [arXiv 2410.10449](https://arxiv.org/abs/2410.10449) [abstract]
- **Reasoning Under Uncertainty over explicit discrete distributions** (2509.10739, cites DeLLMa): tasks are mode identification, MLE and sample generation over joint and conditional distributions. Performance degrades by more than 60% as context length increases — [arXiv 2509.10739](https://arxiv.org/abs/2509.10739) [abstract]
- **Bayesian Teaching** (Google; Nature Communications): LLMs fall short of a normative Bayesian assistant on preference inference. Fine-tuning on Bayesian predictions improves and generalizes — [arXiv 2503.17523](https://arxiv.org/abs/2503.17523) [abstract]
- **Newsvendor / inventory**:
  - The classic optimum is the critical fractile P[d ≤ q*] = (p−c)/p.
  - AIM-Bench (2508.11416) tests framing, anchoring, pull-to-centre and bullwhip over 20-round newsvendor and other replenishment settings.
  - "Large Language Newsvendor" (2512.12552) runs 15-round dynamic experiments with GPT-4, GPT-4o and LLaMA-8B. Biases persist even with formulas provided.
  - InventoryBench (via chatpaper summary) has 1,320 instances: 720 synthetic and 600 from H&M sales data.
  - gym-invmgmt (2605.11355) provides Newsvendor, multi-echelon and network environments.
  - Source: [AIM-Bench](https://arxiv.org/abs/2508.11416); [LL Newsvendor](https://arxiv.org/abs/2512.12552); [stochastic OR study 2506.23924](https://arxiv.org/pdf/2506.23924); [InventoryBench summary](https://chatpaper.com/paper/237374); [gym-invmgmt](https://arxiv.org/pdf/2605.11355) [abstract/snippet]
- **Stochastic optimization formulation** (2508.17200, cites DeLLMa): ChatGPT formulates chance-constrained and two-stage SMILP problems, scored with a soft-scoring metric. Tests modelling, not decisions — [arXiv 2508.17200](https://arxiv.org/abs/2508.17200) [abstract]
- **Clinical**:
  - arXiv 2609.23999 uses a public diabetes dataset, 11 FN:FP cost ratios and 3 phrasings, framed by Pauker–Kassirer thresholds p* = Harm/(Harm+Benefit). Only 2 of 12 model-phrasings showed cost-correct ordering.
  - ClinDet-Bench (2602.22771, ACL 2026 Industry, public) uses clinical scoring systems to test whether a decision is determinable under missing information.
  - MedQAbstain (ACL 2026) adds an abstain option to MCQA.
  - Source: [2609.23999](https://arxiv.org/abs/2609.23999); [ClinDet-Bench](https://arxiv.org/abs/2602.22771); [MedQAbstain](https://aclanthology.org/2026.acl-long.1365/) [abstract/snippet]
- **TextBandit** (2510.13878): multi-armed bandits with purely verbal feedback. Qwen3-4B reached an 89.2% best-arm rate. Bandits have a known optimal arm — [arXiv 2510.13878](https://arxiv.org/abs/2510.13878) [abstract]

### Inferences
- The best plan for component-wise validation of DeLLMa: build a synthetic generator in the style of 2609.38005 or QUITE. Specify a known Bayesian network and payoff table in text, present k discrete actions, and measure:
  - belief error: DeLLMa's forecast vs. the true posterior;
  - utility error: elicited Bradley-Terry utility vs. the true payoff ranking;
  - decision regret.
  This is cheap: hundreds of instances, no leakage risk, exact ground truth.
- The newsvendor problem with a discretized order set and a demand distribution described in text is a ready-made "known-optimal" DeLLMa task. Actions = order quantities, states = demand levels, utility = profit, and the closed-form optimum is the critical fractile. Very low adaptation effort.
- The clinical threshold design (vary cost ratio, check the decision shifts correctly) is a good stress test for DeLLMa's utility-elicitation stage.

### Gaps
- No released code was confirmed for 2609.38005. QUITE's GitHub URL and license were not checked. AIM-Bench and InventoryBench repos were not checked.
- I did not find a public, text-rich benchmark that has both a known generative model and a realistic DeLLMa-style report context. It appears to be a gap in the literature, but this was not exhaustively verified.
- EVOLvE/BanditBench, BALROG and similar agent suites were not checked in this session.

## Summary catalog (for selection)

| Benchmark | GT type | Instances | Actions | Context | Leakage control | Release | Fit to DeLLMa / effort |
|---|---|---|---|---|---|---|---|
| DeLLMa Agri/Stocks (via DecisionFlow repo) | realized, single world | 120/domain | 2–7 discrete | USDA report / prices | none (2021–23) | GitHub | native; noisy |
| DeFine earnings calls | realized 30-day return, many worlds | 11,950 (587 test, 2024) | 5 ratings | ~10k-token transcripts | post-cutoff test | not released | high fit; rebuild needed (medium) |
| Prophet Arena | realized Kalshi resolution + market prices | 1,367 events / 72,136 markets | buy Yes/No (+choose among outcomes) | event text (+news) | live / post-cutoff | HF 100-event subset | high fit for forecast+EU; utility known (low–medium) |
| KalshiBench | realized binary | 1,531 (300 post-2025-10) | binary | question text | temporal filter | reportedly open | medium; add payoffs |
| ForecastBench | realized | 1,000 rolling | probability | question text | by construction | leaderboard | forecast-only; add payoffs |
| FutureX | realized | live, daily | varied | web/agent | by construction | ICLR 2026 | agentic, costly |
| StockBench | realized market path | 82 trading days | buy/sell/hold | prices, news | post-cutoff 2025 | code open | single-world issue |
| 2609.38005 diagnostic | normative Bayes-optimal | 245/feature size; 1,000 RL | binary | tabular examples | synthetic | "will be on GitHub" | component-wise check (low) |
| QUITE / BLInD | exact probability | (counts not verified) | n/a (probability) | text BN | synthetic/templated | QUITE on GitHub | belief stage only |
| AIM-Bench / InventoryBench / newsvendor | closed-form optimum | 1,320 (InventoryBench) | order qty | text + numbers | synthetic/H&M | partly | known-optimal; low |
| STEER / STEER-ME | normative rationality | 64 / 58 elements | MCQ | text | auto-generation | site + code | utility/rationality only |
| Jia et al. / LLM economicus / lotteries | normative or human | MPL lists | discrete | explicit lotteries | n/a | varies | utility stage only |
| RiskEval / BAS | known optimal abstention | QA-sized | answer/abstain | QA | depends on QA set | n/a verified | decision given confidence |
