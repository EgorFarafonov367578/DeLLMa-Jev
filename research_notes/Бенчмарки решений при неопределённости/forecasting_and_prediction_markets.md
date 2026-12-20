# Forecasting benchmarks and prediction-market datasets as a basis for DeLLMa-style decision problems

Scope: LLM forecasting benchmarks and prediction-market datasets whose outcomes have actually resolved, judged on whether they can supply many independent realized outcomes for DeLLMa (enumerate states, forecast probabilities, elicit utility, take argmax EU). Current date 2026-11-01. Research done with a limited budget of about 18 search/fetch calls. Numbers taken only from search snippets or secondary summaries are flagged.

## Q1. Catalog: what each benchmark/dataset contains (size, question types, resolution source, dates, context, leakage controls, access, market prices, live vs static)

### Takeaway
Three datasets fit DeLLMa best, because they ship market prices that can serve as payoffs:
- **Prophet Arena**: Kalshi, multi-outcome events, news context plus market prices, about 1.4k events. Only a 100-event subset is public on HF.
- **KalshiBench**: binary Kalshi questions after Oct 2025, released on HF/GitHub. As released it has no prices.
- **ForecastBench datasets**: biweekly question sets with nightly resolutions, CC BY-SA, GitHub/HF. Its market questions carry crowd/market values.

Two candidates beat raw web data on leakage control: Bench-to-the-Future (frozen web corpus, access on request) and ForecastBench-Sim (simulated Freeciv worlds, no real-world leakage at all). Older static sets (Autocast, ForecastQA, Halawi et al.) all resolve before most current models' training cutoffs, so they suit only pipeline debugging.

### Cited Findings

**Prophet Arena (UChicago; "LLM-as-a-Prophet", ICLR 2026, arXiv 2510.17638)**
- 1,367 resolved events covering 72,136 binary markets as of an 11 Oct 2025 cutoff. Events come from Kalshi through a live pipeline adding about 20 events/day. One event can hold several binary markets, either mutually exclusive or non-exclusive. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- Category mix: 76% Sports, 8% Entertainment, 7% Politics, 9% Other. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- Context given to models: news sources found by a GPT-4o search agent (titles, snippets, timestamps, URLs) plus market data (latest Yes/No contract prices and trading volumes). All models get the same retrieval context. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- Leakage controls: live markets only, and forecasts made within 3 hours of resolution are excluded. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- Public release: a 100-event subset on HF, `prophetarena/Prophet-Arena-Subset-100`. No dataset license or full-data repo was visible in the paper's first 100k characters. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- The scoring and ranking method is described on a blog. — [ai-prophet pm_ranking blog](https://ai-prophet.github.io/pm_ranking/blogpost/ranking_llm_250727.html)

**KalshiBench (Lukas Nel, Lotus AI / 2084 Collective; arXiv 2512.16030, Dec 2025)**
- Full dataset: 1,531 cleaned, deduplicated Kalshi questions from Sep 2021 to Nov 2025, in 16 categories. Evaluation uses 300 sampled questions (seed 42) from Oct–Nov 2025. — [arXiv 2512.16030](https://arxiv.org/html/2512.16030)
- Questions are binary only; multi-outcome markets are explicitly out of scope. Fields: id, question, description, category, close_time, ground_truth. No market prices are mentioned. — [arXiv 2512.16030](https://arxiv.org/html/2512.16030)
- Leakage control: keep only questions resolving after the latest model cutoff, set at 1 Oct 2025. The authors acknowledge that indirect hindsight leakage is still possible. — [arXiv 2512.16030](https://arxiv.org/html/2512.16030)
- Access: HF `2084Collective/kalshibench-v2`, GitHub `2084collective/kalshibench`. The paper is CC BY 4.0; no separate dataset license is stated. — [arXiv 2512.16030](https://arxiv.org/html/2512.16030)
- Results: every model was overconfident. Claude Opus 4.5 had ECE 0.120 and was the only model with a positive Brier Skill Score (0.057). GPT-5.2-XHigh had ECE 0.395. — [arXiv 2512.16030](https://arxiv.org/html/2512.16030)

**ForecastBench (Karger et al., ICLR 2025, arXiv 2409.19839; Forecasting Research Institute)**
- Every two weeks, 1,000 questions are sampled from a question bank. Question sets and their resolutions are published as JSON. — [ICLR 2025 slides](https://www.iclr.cc/media/iclr-2025/Slides/28507.pdf); [arXiv 2409.19839](https://arxiv.org/pdf/2409.19839)
- Data repo: `github.com/forecastingresearch/forecastbench-datasets`, mirrored at HF `forecastingresearch/forecastbench-datasets`, CC BY-SA 4.0. The code repo is MIT. — [forecastbench.org/datasets](https://www.forecastbench.org/datasets/); [ICLR 2025 slides](https://www.iclr.cc/media/iclr-2025/Slides/28507.pdf)
- Release cadence: question sets every two weeks; resolution sets and leaderboards nightly; "question fixed effects" (difficulty) nightly. Superforecaster and public survey forecasts and all submitted forecast sets (1.2 GB) can be downloaded. — [forecastbench.org/datasets](https://www.forecastbench.org/datasets/)
- A later paper uses snapshot "FB-8-14" (602 questions, as of 14 Aug 2025) and a market-sourced subset "FB-Market" (76 questions). — [AIA Forecaster tech report, arXiv 2511.07678](https://arxiv.org/pdf/2511.07678) (seen in a search snippet only)
- Reported Brier scores: LLMs with crowd access about 0.122, without about 0.136, general public 0.121, superforecasters 0.096. — cited secondhand in [Foresight Arena, arXiv 2605.00420](https://arxiv.org/html/2605.00420v1). That paper attributes ForecastBench to "Zou et al.", which looks like a citation error, so treat these numbers with caution.
- Question mix: heavy on security and defense, and many non-market questions follow a few time-series templates. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)

**ForecastBench-Sim (Lee, Merrill, Karger; arXiv 2606.18686, Jun 2026)**
- Simulated-world benchmark built on Freeciv / CivRealm rollouts:
  - 4,655 binary questions (30 models), from 10 templates over 11 worlds.
  - 2,310 continuous questions (31 models), asking for 5 quantiles, from 6 templates.
  - Forecasters see a structured world report at turn 60; targets are turns 90–270.
- Scoring: Brier for binary, CRPS for continuous. There is no web retrieval, and outcomes cannot leak because they are generated and withheld. — [arXiv 2606.18686](https://arxiv.org/html/2606.18686)
- No repository URL appeared in the fetched text, only a mention of "release artifacts". — [arXiv 2606.18686](https://arxiv.org/html/2606.18686)

**Bench to the Future, BTF-1/2/3 (FutureSearch)**
- BTF-1 (arXiv 2506.21558, Jun 2025) is a "pastcasting" benchmark. Each question ships with a frozen snapshot of tens of thousands of web pages, captured when the question was created, so agents can research offline. Access is by email to hello@futuresearch.ai. — [arXiv 2506.21558](https://arxiv.org/abs/2506.21558v1); [alphaXiv benchmark page](https://alphaxiv.org/benchmarks/futuresearch/bench-to-the-future)
- BTF-2 (arXiv 2604.26106) has 1,417 questions over a frozen 15M-document corpus; BTF-1 had 299 questions. BTF-2 is CC BY-NC-SA 4.0 per the arXiv header. — [arXiv 2604.26106](https://arxiv.org/html/2604.26106v1) (snippet)
- BTF-3: FutureSearch reports 1,007 resolved questions (759 binary, 248 numeric). Epoch AI lists 1,907 (1,515 binary, 392 numeric). The two counts conflict and are unresolved. — [FutureSearch evals](https://evals.futuresearch.ai/); [Epoch AI btf-3](https://epoch.ai/benchmarks/btf-3)

**FutureX (ByteDance Seed et al.; ICLR 2026, arXiv 2508.11987)**
- Live benchmark that updates daily through an automated question/answer pipeline. It contains only future events, so it is "contamination-free". 25 models/agents were evaluated across 4 difficulty tiers: Basic, Wide Search, Deep Search, Super Agent. — [ICLR 2026 proceedings](https://proceedings.iclr.cc/paper_files/paper/2026/hash/21315abf210cef71317e887e9cda78b3-Abstract-Conference.html); [arXiv 2508.11987](https://arxiv.org/abs/2508.11987v3)
- Reported failure modes include being fooled by fake web pages and problems with temporal validity. — [ICLR 2026 proceedings](https://proceedings.iclr.cc/paper_files/paper/2026/hash/21315abf210cef71317e887e9cda78b3-Abstract-Conference.html)
- Sources disagree on the number of source websites: 128 in v1 versus 195 in a later summary. The paper license is CC BY-NC-SA 4.0. The abstract page links an HF Space but no dataset. — [arXiv 2508.11987](https://arxiv.org/abs/2508.11987v3); [Liner summary](https://liner.com/review/futurex-an-advanced-live-benchmark-for-llm-agents-in-future)

**PROPHET (Peking Univ. et al.; arXiv 2504.01509, Apr 2025, revised Jan 2026)**
- Each question comes with downloaded news articles (a RAG setting). The authors propose a Causal Intervened Likelihood (CIL) score of how "inferable" a question is from that news, and filter to inferable questions. Data is on GitHub. — [arXiv 2504.01509](https://arxiv.org/html/2504.01509v2)
- The Pitfalls paper estimates that at least 10% of questions in Tao et al. (2025), which appears to be the PROPHET line of work, are trivial. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)

**MIRAI (arXiv 2407.01231; NeurIPS 2025 D&B)**
- Built on GDELT: relational forecasting of international events at several horizons. The database has about 992k GDELT records (59k unique events) and about 297k news articles. Agents query it through code-based tools. — [arXiv 2407.01231](https://arxiv.org/pdf/2407.01231); [NeurIPS 2025](https://neurips.cc/virtual/2025/124542)
- The NeurIPS version periodically pulls fresh events, so new test splits can postdate model cutoffs. Best reported score: GPT-4o + ReAct at 29.6 F1 on second-level relations. — [NeurIPS 2025](https://neurips.cc/virtual/2025/124542)

**Halawi et al. 2024, "Approaching Human-Level Forecasting" (NeurIPS 2024, arXiv 2402.18563)**
- Questions come from Metaculus, Good Judgment Open, INFER, Polymarket and Manifold. Retrieval runs at up to 5 dates within each question's window. The test set is binary questions published after 1 Jun 2023. — [ar5iv 2402.18563](https://ar5iv.labs.arxiv.org/html/2402.18563)
- The raw HF release (`YuehHanChen/forecasting_raw`) has 50,343 questions from 2015–2024 and 6,534,042 user forecasts, under Apache-2.0. The user-forecast time series acts as a crowd-price history. — [HF README](https://huggingface.co/datasets/YuehHanChen/forecasting_raw/raw/main/README.md)
- At least 3.8% of its questions resolved early, which is logical leakage. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)

**Autocast / IntervalQA (Zou et al., NeurIPS 2022 D&B, arXiv 2206.15474)**
- Autocast has thousands of questions from Metaculus, Good Judgment Open and CSET Foretell, with a date-organized news corpus of about 200 GB from Common Crawl. IntervalQA is an auxiliary numeric-question dataset for calibration. Best model accuracy was about 65% versus about 92% for human experts (secondary summary). HF: `AlgoveraAI/autocast`; GitHub: `andyzoujm/autocast`. — [arXiv 2206.15474](https://arxiv.org/pdf/2206.15474v2); [HF](https://huggingface.co/datasets/AlgoveraAI/autocast)
- The Autocast authors criticize ForecastQA (Jin et al., ACL 2021) for questions written by crowdworkers with no forecasting experience and for a human baseline collected retrospectively. — [arXiv 2206.15474](https://arxiv.org/pdf/2206.15474v2)
- The Pitfalls paper adds that news-generated question sets contain shortcuts: a DeBERTa classifier reached up to 80% on a 4-option set where chance is 25%. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)

**Raw prediction-market data sources (for building your own set)**
- **Kalshi API.** Settled markets older than a cutoff (by `market_settled_ts`) move to historical endpoints:
  - `GET /historical/cutoff`
  - `GET /historical/markets`
  - `GET /historical/markets/{ticker}/candlesticks` (with `start_ts`, `end_ts`, `period_interval`)
  - `GET /historical/trades`

  Live candlesticks come at 1-minute, 1-hour or 1-day resolution. To get a full history, query both the live and historical endpoints and merge. — [Kalshi docs: historical data](https://docs.kalshi.com/getting_started/historical_data); [kalshi-typescript HistoricalApi](https://cdn.jsdelivr.net/npm/kalshi-typescript@3.13.0/docs/HistoricalApi.md)
- **Polymarket.** Resolved binary markets with price histories can be collected from the public Gamma API and the CLOB `prices-history` endpoint. One example is a 200-market dataset on IEEE DataPort. — [IEEE DataPort](https://ieee-dataport.org/documents/raw-200-market-dataset-collected-polymarket-api)
- **HF dumps of Polymarket data:**
  - `SII-WANGZJ/Polymarket_data`: about 107 GB, more than 1.1B records of trades, markets, users and more. — [HF](https://huggingface.co/datasets/SII-WANGZJ/Polymarket_data/blob/main/README.md)
  - `valctrl/politics1m`: 5-minute OHLC for resolved political markets. — [HF](https://huggingface.co/datasets/valctrl/politics1m/blob/main/README.md)
  - `CK0607/closed-manifold`: closed Polymarket markets from Jan–Jun 2025, despite the name. — [HF](https://huggingface.co/datasets/CK0607/closed-manifold/blob/main/README.md)

  I did not open the dataset cards to check their contents.
- **PredictionMarketBench** (arXiv 2602.00133, Jan 2026) releases four Kalshi episodes (crypto, weather, sports) as raw exchange streams (orderbook, trades, lifecycle, settlement), with a deterministic replay simulator that models fees. GitHub: `oddpool/PredictionMarketBench`. — [arXiv 2602.00133](https://arxiv.org/abs/2602.00133)

### Inferences
- **Best ready-made match for DeLLMa's "choose one of K outcomes".** Prophet Arena's events are multi-market (e.g., "who wins match X"), and the paper's context already contains market prices. That gives a natural action set (which contract to buy), a payoff (1/price if it wins), and many independent outcomes. The blocker is that only 100 events are public; a larger set would have to be rebuilt from Kalshi APIs using the same recipe.
- **KalshiBench is the cleanest public post-cutoff set**, but it is binary and ships without prices. Turning it into a decision problem means fetching each ticker's price at decision time from the Kalshi historical candlesticks API.
- **ForecastBench gives the most volume under a permissive license.** It has resolutions and some market/crowd values, but its non-market questions (ACLED, FRED and similar time series) are templated, so many instances are near-duplicates.
- **ForecastBench-Sim is attractive because it removes leakage and the one-world problem entirely**: there are 11 worlds and you can generate more. The cost is that the context is a game report rather than natural news.
- **Leakage relative to the Jev / deepseek-v4-flash cutoffs**: any set resolving before roughly mid-2025 is probably contaminated for 2026 models. Prefer Prophet Arena (2025), KalshiBench Oct–Nov 2025, recent ForecastBench rounds, BTF-3, or self-collected Kalshi/Polymarket markets resolving in 2026.

### Gaps
- FutureX per-week question counts, answer types, and whether past questions with answers are downloadable: the abstract does not say, and I did not read the full PDF.
- Exact Autocast and ForecastQA sizes. From memory (unverified) they are about 6.7k and about 10k questions; check the papers.
- The ForecastBench question-set JSON schema (e.g., `freeze_datetime_value`, background fields): the site page did not list them. Check the GitHub `datasets/question_sets` directory.
- The full Prophet Arena dataset license and whether the full 1.4k events are available beyond the 100-event HF subset.
- I found no sources for OpenForecast, "TimeTravel", or FutureBench within budget; they are not verified here.
- Whether the Manifold API exposes full bet/price history: not checked. My background knowledge says it does, but this is unverified.

## Q2. Have papers already framed forecasting as betting/decision tasks with utility? What metrics?

### Takeaway
Yes, and several did so in 2025–2026:
- Prophet Arena simulates risk-neutral betting against Kalshi prices: a $1 budget per market, buying whichever side has the higher expected payoff.
- Prediction Arena traded real capital on Kalshi and Polymarket.
- PredictionMarketBench offers order-book replay with fees.
- LiveTradeBench covers Polymarket alongside stocks.
- PolySwarm uses quarter-Kelly sizing.

A counter-current (Foresight Arena, the Pitfalls paper) argues P&L mixes up forecasting skill with sizing, timing and risk appetite. It recommends proper scores plus "alpha over the market" and risk-adjusted returns. Reported results: LLMs are roughly market-level on Brier but mostly lose money after paying market prices.

### Cited Findings
- **Prophet Arena betting rule.** Each market gets a $1 budget. If p/q_Y ≥ (1−p)/q_N, buy 1/q_Y Yes shares; otherwise buy 1/q_N No shares. A winning bet pays the number of contracts. The authors call this optimal under risk neutrality. Appendix B.5 covers other risk preferences and Appendix C.2 the Sharpe ratio. Metrics are Brier, binned ECE and Average Return, with bootstrap 95% CIs. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- **Prophet Arena results** (1,367 events), Brier / ECE / average return per $1:

  | Model | Brier | ECE | Return per $1 |
  |---|---|---|---|
  | GPT-5 | 0.184 | 0.042 | 0.943 |
  | Grok-4 | 0.189 | 0.043 | 0.864 |
  | Claude Sonnet 4 | 0.194 | 0.041 | 0.909 |
  | Llama-4-Scout | 0.219 | 0.060 | 0.805 |
  | Market baseline | 0.187 | 0.069 | 0.899 |

  No model breaks even (return above 1.0). LLMs are better calibrated than the market. Adding news only slightly helps over market data alone, and mainly reduces variance. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- **Prediction Arena** (Zhang et al., arXiv 2604.07355, Mar 2026). Ran 12 Jan – 9 Mar 2026 (57 days). Cohort 1 had six frontier models trading with real capital, $10k each, on Kalshi and Polymarket, acting every 15–45 minutes. Results:
  - Kalshi returns ranged from −16.0% to −30.8%, averaging −22.6%; Polymarket averaged −1.1%.
  - In Cohort 2 (3-day paper trading), gemini-3.1-pro-preview made +6.02% on Polymarket.
  - Research volume did not correlate with outcomes.

  No dataset or code repository is linked. — [arXiv 2604.07355](https://arxiv.org/abs/2604.07355)
- **Foresight Arena** (arXiv 2605.00420, May 2026). Runs on-chain with commit-reveal on Polymarket binary markets: about 7 markets per round, 50 rounds, about 350 predictions per agent. The main metric is Brier. "Alpha" is the Brier of the Polymarket mid-price at the commit deadline minus the agent's Brier, so an agent that copies the market scores 0. Alpha is further split via Murphy decomposition.
  - The authors argue P&L conflates forecasting with timing, position sizing and risk appetite.
  - Agents' tools apparently expose the current YES price, and some agents condition heavily on it.
  - Code: `github.com/foresight-arena/contracts`; leaderboard and traces at foresightarena.xyz.
  
  — [arXiv 2605.00420](https://arxiv.org/html/2605.00420v1)
- **PolySwarm** (arXiv 2604.03888, Apr 2026): 50 LLM personas on Polymarket with quarter-Kelly sizing; its claims are about calibration, not a profit benchmark. — [alphaXiv 2604.03888](https://www.alphaxiv.org/abs/2604.03888) (snippet only)
- **LiveTradeBench** (arXiv 2511.03628): live trading over US equities and Polymarket. LMArena scores were uncorrelated or negatively correlated with trading results (Spearman about −0.38 on Polymarket). — [emergentmind 2511.03628](https://api.emergentmind.com/papers/2511.03628) (snippet only, unverified)
- **PredictionMarketBench** (arXiv 2602.00133): SWE-bench-style replay with maker/taker semantics and fees. Naive LLM agents can underperform, while fee-aware algorithmic strategies remain competitive. — [arXiv 2602.00133](https://arxiv.org/abs/2602.00133)
- **Pitfalls in Evaluating LM Forecasters** (Paleka, Goel, Geiping, Tramèr; ICLR 2026, arXiv 2506.00723) on betting and contests:
  - Maximizing the chance of ranking first rewards correlated, high-variance "committed" bets, such as conditioning everything on one election outcome.
  - Winner's curse: the top-ranked model may simply be the most overconfident.
  - Fixes: evaluate on multiple disjoint backtest periods and report risk-adjusted returns.
  - Calibration can reward uninformative forecasts, and Brier is not comparable across base rates.
  - Label noise breaks the strict propriety of the log score; Polymarket has had disputed resolutions, and Perplexity-based resolution had 1–5% errors.
  
  — [arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)
- **KalshiBench** uses only forecasting metrics (accuracy, F1, Brier, Brier Skill Score, ECE, MCE, overconfidence rates) and no betting. — [arXiv 2512.16030](https://arxiv.org/html/2512.16030)

### Inferences
- **The Prophet Arena rule is exactly a DeLLMa argmax-EU step.** States are the outcomes; actions are "buy Yes" / "buy No", or "buy contract k" in multi-outcome events. The utility of (action, state) is 1/q_k if state = k, else 0. So DeLLMa's ranking and utility-elicitation machinery could be swapped in for, or compared against, the raw-probability rule.
- **The interesting DeLLMa angle is utility elicitation.** A fixed risk-neutral payoff makes elicitation trivial. To exercise it, give the LLM a stated goal (e.g., log-wealth/Kelly, or risk aversion with a budget), so the elicited utility differs from the raw payoff, then score against the true realized utility.
- **Because the market already prices the outcomes**, a "returns ≥ 1.0" or "alpha > 0" metric is the natural bar. Prophet Arena's evidence suggests most LLMs fall below it, so effect sizes between DeLLMa variants may be small. Expect to need hundreds of events and bootstrap CIs.

### Gaps
- Prophet Arena Appendix B.5 (risk-averse utilities) and C.2 (Sharpe) were past the fetched portion; their exact formulas are not captured.
- I found no paper that frames this as explicit Kelly/log-utility evaluation of LLM forecasts on resolved markets, beyond PolySwarm's position sizing. This may exist but was not found within budget.
- LiveTradeBench and PolySwarm details come from snippets only.

## Q3. Practical recipe for 200–500 DeLLMa decision problems from multi-outcome markets, and pitfalls

### Takeaway
1. Collect Kalshi multi-market events (or Polymarket negRisk / multi-outcome groups) that resolved after the models' release dates.
2. For each event, freeze a decision time t0, some hours or days before close. Record every outcome's price at t0 from historical candlesticks, plus a news snapshot retrieved with date ≤ t0.
3. Actions: "back outcome k" (k = 1..K) or "abstain". Realized utility = payout/price − 1 for the backed outcome.

Main pitfalls:
- Showing prices to the model as context can let it simply copy the market.
- Date-filtered retrieval is leaky.
- Questions selected with knowledge of their resolution, plus near-resolution timing, make questions trivial.
- Sports dominate Kalshi.
- Small edges need many events and bootstrap CIs.

### Cited Findings
- **Prices at decision time are available.** Kalshi exposes historical markets and per-ticker candlesticks for settled markets, with time-window parameters. — [Kalshi docs](https://docs.kalshi.com/getting_started/historical_data)
- Polymarket offers the Gamma API (metadata, resolution) and CLOB `prices-history` (price series) for resolved markets. — [IEEE DataPort](https://ieee-dataport.org/documents/raw-200-market-dataset-collected-polymarket-api)
- **Multi-outcome structure.** Prophet Arena events contain multiple binary markets that may be mutually exclusive or not. Prophet Arena removes forecasts made within 3 hours of resolution, because near resolution retrieval dominates and markets beat LLMs at short horizons; LLMs do better at long horizons. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2); [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10009102)
- **Piggybacking on prices.** If an LLM can see market or crowd forecasts, it can copy them, and comparing against a crowd it can read is circular. Recommendation: measure edge over the crowd, and withhold market prices when backtesting. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)
- Foresight Arena's "Alpha" (agent Brier versus market mid-price Brier at the commit deadline) neutralizes copying: an agent that copies scores 0. — [arXiv 2605.00420](https://arxiv.org/html/2605.00420v1)
- **Date-restricted retrieval is unreliable.** Pages carry wrong dates, sidebars and comments contain later facts, and rankers encode later associations (e.g., "jan 6"). Cutoffs are also unreliable: models can recall events after their stated cutoff. Mitigations: treat the release date as the knowledge bound plus a buffer of a few months; use restricted retrieval such as Wikipedia snapshots or per-period indexes. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)
- A 2026 ACL short paper also reports that date-filtered search leaks post-cutoff information into retrieval for Halawi-style systems. — [ACL 2026 short.65](https://aclanthology.org/2026.acl-short.65.pdf) (search snippet only)
- **Frozen corpora as an alternative.** BTF ships a frozen web snapshot per question, and BTF-2 uses a 15M-document corpus. — [arXiv 2506.21558](https://arxiv.org/abs/2506.21558v1); [arXiv 2604.26106](https://arxiv.org/html/2604.26106v1)
- **Skew and selection.** Polymarket leans toward crypto and sports, and Manifold has many personal questions. Volume filters remove many valid short-horizon questions. Questions chosen with knowledge of their resolution are leaky. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)
- Prophet Arena itself is 76% sports. — [arXiv 2510.17638v2](https://arxiv.org/html/2510.17638v2)
- **Fees and execution matter for realistic P&L.** Naive agents can lose on transaction costs and settlement. — [PredictionMarketBench, arXiv 2602.00133](https://arxiv.org/abs/2602.00133)
- **Label noise.** Disputed Polymarket resolutions exist. — [Pitfalls, arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)

### Inferences (proposed recipe; my synthesis, not taken from any one source)
1. **Pool.** Kalshi events with 3–10 mutually exclusive markets (e.g., election winners, "which bracket will CPI/temperature/box office fall in", award winners, sports-match winners), settled between about 2026-01 and now. Filter by volume, drop events resolving within a few hours of t0, and cap per-series counts to avoid near-duplicates (e.g., daily weather series). Stratify by category so sports stay at most about 30–40%.
2. **Decision time t0.** For example, 24–72 h, or a fixed fraction of the event lifetime, before close. Record mid or ask prices q_k(t0) from candlesticks, and normalize if the prices sum to more than 1 (overround).
3. **Decision problem.**
   - States = the K outcomes, which is DeLLMa's latent state, or finer-grained factors the LLM enumerates.
   - Actions = {back k for k = 1..K} ∪ {abstain}.
   - Utility U(back k, state j) = (1/q_k − 1)·1[j = k] − 1·1[j ≠ k], per $1; U(abstain) = 0.
   - Optional variants: log-wealth or Kelly utility, or a fixed budget split across outcomes, to make utility elicitation non-trivial.
4. **Two regimes to report separately.**
   - A, prices hidden: forecasting skill. Utility is still computed from the hidden q_k.
   - B, prices shown: tests whether the method adds anything beyond the market. Score as excess return or Alpha relative to "follow the market favorite".
5. **Context.** A news snapshot from a frozen index (e.g., GDELT, Common Crawl news, or a per-period index) built before t0, rather than live date-filtered web search. Use the same snapshot for all methods, as Prophet Arena does. Keep the event description and rules text.
6. **Metrics.** Mean realized return per $1 with bootstrap CIs over events, hit rate, Brier/log score of the implied distribution, and Alpha relative to the market. Optionally add a Sharpe-like ratio and evaluate on multiple disjoint periods.
7. **Size and power.** With returns per bet near 0.9–0.95 and very high variance (payoffs up to 1/q), 200–500 events probably detect only large differences. Paired comparisons across methods on the same events, plus a Brier/log-score difference, give more power than raw P&L.
8. **Alternative with no leakage.** Use ForecastBench-Sim style simulated worlds, or other synthetic generators, as a controlled complement. Each world gives independent realized outcomes, though it is not "real-world".

### Gaps
- No source gives a validated recipe or size for decision problems with "back one of K outcomes"; the recipe above is my synthesis.
- I did not verify the Polymarket negRisk / multi-outcome API fields, the exact Kalshi fee schedule, or whether Kalshi candlesticks are public without authentication. Only a secondary blog ([predictionhunt](https://www.predictionhunt.com/blog/polymarket-kalshi-historical-data)) claims the historical endpoints are public.
- Statistical power for 200–500 events is a rough estimate, not computed from data.
