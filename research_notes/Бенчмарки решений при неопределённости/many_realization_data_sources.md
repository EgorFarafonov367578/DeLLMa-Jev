# Data sources for DeLLMa-style decision benchmarks with many independent realized outcomes

Scope: public data from which one can build P = (Goal, Actions, Context) decision problems whose
ground-truth utilities come from *many* independently realized outcomes (different years, regions,
months, items), rather than one shared outcome vector. Current date 2026-11-01.

Notes on the current codebase, read locally from `DeLLMa/src/dellma/context.py`,
`ground_truth.py` and `configs/domains/*.yaml`:
- A domain is one YAML file with `products`, `context` and `ground_truth`.
- `usda_report` = `report: <txt>` plus `statistics: <CSV of this season's yield/price per product>`.
  `next_season_revenue` = `yield_per_acre × price_per_unit` read from the next season's CSV.
- `price_history` = `prices_dir`, `buy_date`, `sell_date`, `history_months`. `holding_return` = close(sell)/open(buy) − 1.
- So a new "realization" is a new YAML plus 1 report txt and 2 stats CSVs (agri), or a new
  buy/sell date pair (stocks). No code change is needed when the new world fits these two shapes.
  The cost is data collection, plus a per-YAML `dellma forecast` (report summary) call.

---

## Q1. Agriculture: how many years, issues, states and crops can USDA ERS/NASS supply?

### Takeaway
USDA can support roughly 25–30 independent "seasons" per commodity group, with Fruit & Tree Nuts
Outlook issues from Aug 1995 to Jul 2025, and NASS state-level price and yield by year through
Quick Stats. That is enough for 10+ years × several states × several crop menus. Field crops
(WASDE, monthly since 1973) give hundreds of monthly report → realized-price pairs. The binding
constraint is that years are the independent unit: states within a year share national price shocks.

### Cited Findings
- **Fruit and Tree Nuts Outlook (ERS, series FTS).** The ESMIS archive's date filter starts at August 1995. The latest release is FTS-382, Jul 24 2025, and FTS-381 came out Mar 27 2025. The listing has about 12 pages × 10 releases, so roughly 110–120 issues. Frequency is "Seasonal": recent issues cluster in March and September, plus July in 2024 and 2025, and older years also have May, June and November issues. Format is PDF plus an HTML view, with data tables in the separate Fruit and Tree Nut Yearbook. No 2026 edition is listed, and the page does not say the series is discontinued. Earlier titles were "The Fruit Situation". — [ESMIS: Fruit and Tree Nuts Outlook](https://esmis.nal.usda.gov/publication/fruit-and-tree-nuts-outlook)
- The old Cornell Mann Library URL (usda.library.cornell.edu) now 301-redirects to esmis.nal.usda.gov, so the archive has moved to the NAL. — [redirect observed from usda.library.cornell.edu/concern/publications/2b88qc22g](https://esmis.nal.usda.gov/concern/publications/2b88qc22g)
- Example of issue content: the Sept 2023 FTS-377 has special articles on organic cherry premiums and on banana/mango/pineapple markets. Issues mix commodity commentary with feature articles. — [ERS publication 107539](https://www.ers.usda.gov/publications/107539)
- **NASS Noncitrus Fruits and Nuts (Annual Summary).** It gives acreage, yield, production, utilization, price and value by state. ESMIS has machine-readable `.txt` as well as `.pdf` for older years, e.g. the 2000, 2001, 2002, 2005, 2006 and 2007 summaries. There are also historical by-state compilations for 1969–74 and 1974–78. — [ESMIS Noncitrus Fruits and Nuts](https://esmis.nal.usda.gov/publication/noncitrus-fruits-and-nuts?date=2025-05); [2001 summary txt](https://esmis.nal.usda.gov/sites/default/release-files/zs25x846c/w3763947x/d217qr84t/NoncFruiNu-07-06-2001_Annual_Summary.txt); [1969–74 by state](https://esmis.nal.usda.gov/sites/default/release-files/f1881k89j/4t64gr58b/tm70mz37b/noncitrusfrtnutest_Noncitrus_Fruits_and_Nuts_-_By_State__1969-74.pdf)
- The May 2025 Colorado release says it is the last state-level Non-Citrus Fruits & Nuts Summary from the Mountain Regional Field Office. The national report, which includes state-level data, continues. — [CO Fruit-Nut 05/02/2025](https://data.nass.usda.gov/Statistics_by_State/Colorado/Publications/News_Releases/2025/CO-Fruit-Nut-05022025.pdf); [UT Fruit-Nut 05/02/2025](https://data.nass.usda.gov/Statistics_by_State/Utah/Publications/News_Releases/2025/UT-Fruit-Nut-05022025.pdf)
- State value = utilized production × season-average price. The US average price is derived as US value ÷ US utilized quantity. This matters when building "price × yield" ground truth. — [NASS bulletin sb593 (AgEcon Search)](https://ageconsearch.umn.edu/record/154262/files/sb593.pdf)
- **NASS Quick Stats API.**
  - Endpoints: `GET /api/api_GET/` returns data, max 50,000 rows per request. `get_param_values` and `get_counts` are helpers.
  - A free key is emailed after registration and requires accepting the ToS.
  - Filters: `commodity_desc`, `statisticcat_desc` (e.g. YIELD, PRICE RECEIVED, AREA PLANTED), `agg_level_desc` (STATE/COUNTY), `state_alpha`, `year` (with `__GE`/`__LE` operators), `freq_desc` (ANNUAL/MONTHLY/WEEKLY), `reference_period_desc`.
  - Output is JSON/XML/CSV, and bulk files exist for large pulls.
  - ToS: apps must state that they are not endorsed by NASS, and you may not modify data while presenting it as NASS data. — [Quick Stats API docs](https://quickstats.nass.usda.gov/api)
- **Vegetables and Pulses Outlook (ERS, series VGS).** Issues found include VGS-352 (Dec 2012), VGS-359 (Oct 2017), VGS-360 (Apr 2018), VGS-361 (Oct 2018) and VGS-370 (Apr 2023), plus a 2024 potatoes/pulses issue. It is semiannual-ish, with Outlook Tables covering per-capita use, acreage, production, prices, cash receipts and trade. — [VGS-361 PDF](https://www.ers.usda.gov/sites/default/files/_laserfiche/outlooks/90454/VGS-361.pdf); [ERS Vegetables & Pulses data (archived)](https://webarchive.library.unt.edu/web/20130221203532/http://@ers.usda.gov/data-products/vegetables-and-pulses-data.aspx)
- **WASDE.**
  - Monthly. Its predecessor was first released Sept 17, 1973.
  - ESMIS offers pdf, txt, xls and xml per release.
  - Cornell/Mann also has "Historical WASDE Crop Estimates" in Lotus formats through 1995.
  - A third-party spreadsheet set has corn/sorghum/wheat/soy WASDE history from 1973.
  
  — [Wikipedia: WASDE](https://en.wikipedia.org/wiki/World_Agricultural_Supply_and_Demand_Estimates); [ESMIS WASDE](https://esmis.nal.usda.gov/publication/world-agricultural-supply-and-demand-estimates); [AgManager WASDE history](https://www.agmanager.info/node/9996)

### Inferences
- **Fruit recipe, "California farmer, season t+1".**
  - Context: the September (or July) FTS issue of year t, converted to txt, plus CA year-t stats from Quick Stats (YIELD and PRICE RECEIVED, ANNUAL, STATE=CA).
  - Ground truth: CA year t+1 yield × price.
  - Count: about 25–29 usable seasons (1995/96 → 2024/25). A Sept-2025 issue does not appear to exist, since the latest is Jul 2025, so the last fully post-cutoff world is "Jul 2025 report → 2025 crop", with the realized outcome in the ~May–Jul 2026 NASS Noncitrus summary. I did not verify that the 2026 summary has been published.
  - Each season can be crossed with other fruit states (WA apples/pears/cherries, OR pears, MI tart cherries/apples, NY apples, GA/SC peaches, FL citrus via the separate Citrus Fruits summary). This gives more instances, but they are not independent within a year.
  - Treat (year) as the cluster for bootstrap/CI and (state, product-menu) as within-cluster replication.
- **Crop menus need care.** Product availability changes over time (e.g. series discontinued, units changing between tons and boxes). Utility comparability across products already relies on "$ per acre" in DeLLMa, which is fine if both yield/acre and price/unit are present. Per-acre revenue for perennials like avocado ignores establishment years. This is a known DeLLMa simplification and does not get worse with more years.
- **Field-crop recipe, "Midwest farmer: corn vs soybeans vs wheat vs sorghum".**
  - Context: the March or April WASDE txt (plus NASS Prospective Plantings, if desired) and the prior year's state yield/price.
  - Ground truth: the realized state yield × marketing-year price from Quick Stats.
  - Count: about 50 years × ~10 states. Monthly WASDE issues also allow a "sell now vs store until month m" marketing decision with monthly PRICE RECEIVED as ground truth, giving 12 × 50 instances. This fits `price_history`-like logic, but on monthly NASS prices.
- **Leakage.** Pre-2024 outcomes are almost surely memorized at aggregate level (e.g. "2022 avocado prices rose"). State-by-year fruit yields are long-tail facts and may be less memorized. 2025-season outcomes, realized in 2026 NASS releases, are post-cutoff for most models in use.
- **Adaptation effort: LOW.** The schema is identical (`usda_report` + `next_season_revenue`). The work is a script that (a) downloads FTS PDFs and converts them to txt, and (b) pulls Quick Stats into the existing stats-CSV format per (state, year). The remaining overhead is one `dellma forecast` summary per report.

### Gaps
- Exact count and list of FTS issues per year was not enumerated, only the page count. Whether older (1990s) issues have text-extractable PDFs was not verified.
- I did not verify which fruit/state/year cells in Quick Stats have both YIELD and PRICE RECEIVED. Suppression ("(D)") is common for small states.
- Whether NASS published the 2025-crop Noncitrus summary in 2026, and the 2026 FTS schedule, is unverified (the ESMIS listing showed no 2026 FTS issue).
- I could not confirm the ESMIS archive depth for Feed Outlook, Oil Crops Outlook, Wheat Outlook or Cotton & Wool Outlook. These are likely analogous monthly ERS series (prior knowledge, unverified).

---

## Q2. Stocks and finance: many months × many tickers, text context, leakage control

### Takeaway
Rolling the existing `price_history`/`holding_return` setup over many buy months (e.g. 2015–2026,
about 140 months) gives many weakly-dependent "worlds" at near-zero cost. FNSPID (news 1999–2023)
and SEC EDGAR (free filings API) can add text context. Post-cutoff windows (2025–2026) are the only
reliable leakage control, and StockBench already uses Mar–Jul 2025 for that reason.

### Cited Findings
- **FNSPID (KDD 2024).** 15.7M time-aligned financial news records and 29.7M price records for 4,775 S&P 500 companies, 1999–2023, from 4 news sites. Prices come via Yahoo Finance and news from NASDAQ scraping. It is on HF (`Zihan1004/FNSPID`) with a repo tool to update the news. The arXiv HTML page states license CC BY 4.0. — [arXiv 2402.06698](https://arxiv.org/abs/2402.06698v1); [arXiv HTML (CC BY 4.0)](https://arxiv.org/html/2402.06698v1); [GitHub](https://github.com/Zdong104/FNSPID_Financial_News_Dataset)
- **SEC EDGAR.**
  - `data.sec.gov` serves the submissions and XBRL APIs as JSON, free and with no key.
  - The fair-access limit is 10 requests/second per user, and requests need a User-Agent with name and email. IPs that exceed the limit can be blocked.
  - Separate limits for full-text search and frames were not published in what I found. — [SEC: Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data); [SEC Developer Resources](https://www.sec.gov/developer)
- **StockBench (arXiv 2510.02209, Oct 2025).** Daily buy/sell/hold over Mar–Jul 2025 market data, with the main window of 82 trading days from Mar 3 to Jun 30 2025. The window was chosen to be post-cutoff, and the authors plan continuous updates. Most LLMs did not beat buy-and-hold. — [arXiv 2510.02209](https://arxiv.org/pdf/2510.02209v1); [review](https://www.themoonlight.io/review/stockbench-can-llm-agents-trade-stocks-profitably-in-real-world-markets)

### Inferences
- **Recipe "monthly rolling DeLLMa-stocks".**
  - Keep the 7-ticker menu, or sample menus of 5–7 from a fixed universe such as S&P 100 or sector ETFs.
  - For each month m in 2012–2026, buy_date = first trading day and sell_date = last trading day, with context = 24 monthly averages. This gives about 170 monthly worlds.
  - Independence: monthly cross-sectional rank outcomes are close to independent across months, because return autocorrelation is weak. Market-wide moves cancel out if utilities are evaluated as relative ranks within the menu, which is what DeLLMa's argmax decision cares about.
  - Report results clustered by month.
  - Effort: trivial. It is a YAML template loop, plus price CSVs for more tickers from any free OHLC source.
- **Text-context variant ("analyst" context).** Feed the most recent 10-Q/8-K MD&A excerpt (EDGAR) or the last N FNSPID headlines before buy_date. That needs a new `ContextConfig` kind (e.g. `news_digest`), or reusing `usda_report` with a per-world report txt. Reusing `usda_report` works only if the stats CSV is repurposed, so a small new context class is cleaner (MEDIUM effort).
- **Leakage.**
  - The paper's Dec 2023 window is pre-cutoff for current models.
  - Monthly worlds after each model's stated cutoff should form the headline split. Pre-cutoff months serve as a "memorization-possible" control: a gap between the two splits measures leakage.
  - Anonymizing tickers (e.g. "Stock A, semiconductor, mkt cap X") reduces recall. It also removes the named-company knowledge DeLLMa's state variables rely on, so keep it as an ablation.
- **Crypto.** The same recipe works on BTC/ETH/SOL/etc. with 24/7 daily prices. I did not search for a specific crypto source. Exchange public OHLC endpoints are commonly free (prior knowledge, unverified).

### Gaps
- FNSPID stops at 2023, so it has no post-cutoff coverage. A free, licensable news source covering 2025–2026 was not identified, and the FNSPID updater depends on scraping NASDAQ (ToS unverified).
- Earnings-call transcript datasets and analyst consensus EPS (I/B/E/S via WRDS is subscription-only) were not researched in this pass.
- No verified free source of split/dividend-adjusted daily prices with a clear redistribution license was checked (Yahoo Finance terms are restrictive).

---

## Q3. Other domains with discrete choices and realized outcomes

### Takeaway
The strongest candidates for thousands of independent realizations are:
- **Sports betting.** Choose among bets or matches; odds give the context and results the utility. Tens of thousands of matches per year.
- **Energy/macro outlook series.** Monthly EIA STEO since the 1980s and SPF quarterly since 1968. Text and tables come with vintage dates, and realizations are known.
- **Prediction markets.** Kalshi/Polymarket resolved markets carry rich timestamped prices.
- **NOAA CPC seasonal outlooks.** Monthly verification grids exist since 1995 and support cost-loss style decisions.
- **M5 Walmart (newsvendor).** Good for tabular-only decisions, but all pre-2017.

### Cited Findings
- **football-data.co.uk.**
  - Free CSVs for 22+ European divisions, results since 1993/94 and betting odds since 2000/01 (third-party summary, to be checked on the site).
  - URLs follow the pattern `.../{season}/{league}.csv` (e.g. `2425/E0`). The current season updates weekly.
  - The site claims copyright on the CSV files, so check the terms before redistributing. `soccerdata` (Python) wraps it. — [sports-models-kb summary](https://sports-models-kb.pages.dev/football-data-co-uk); [soccerdata MatchHistory](https://soccerdata.readthedocs.io/en/stable/datasources/MatchHistory.html); [R FootballData note](https://rdrr.io/github/epijim/FootballData/src/data-raw/football_odds.R)
- **The Odds API.** Historical odds snapshots from 2020 (US sports and others) at `/v4/historical/sports/{sport}/odds?date=`. Sources conflict on whether historical access costs extra: a review says it is included on all plans, while OddsPapi, a competitor, says it is a $79–119/mo add-on. Check the official pricing. — [sportsapis.dev review](https://sportsapis.dev/apis/the-odds-api); [OddsPapi comparison (competitor, biased)](https://oddspapi.io/blog/the-odds-api-alternative-comparison/)
- **Kalshi / Polymarket.**
  - Polymarket's Gamma API keeps closed markets queryable (`closed=true`), with public price history and no key.
  - Kalshi has separate `/historical/` endpoints for settled markets back to its 2021 launch.
  - Dune has unified tables (vendor claim).
  - PredictionMarketBench (arXiv 2602.00133) replays Kalshi order books for LLM trading agents.
  - Using resolved-only markets causes selection/survivorship bias. — [PredictionHunt guide](https://www.predictionhunt.com/blog/polymarket-kalshi-historical-data); [PredictionMarketBench](https://arxiv.org/html/2602.00133); [Dune](https://dune.com/blog/kalshi-and-polymarket-data-unified-on-dune-a-macro-and-equity-signal-source); [calibration/selection note](https://dev.to/manja316/when-polymarket-says-70-does-it-happen-70-of-the-time-i-checked-against-194m-price-snapshots-3enj)
- **EIA Short-Term Energy Outlook.**
  - Monthly. It is released on the first Tuesday after the first Thursday.
  - Past editions are PDFs under `eia.gov/outlooks/steo/archives/` (quarterly issues from 1989 or earlier, monthly later). Back issues of quarterly updates go back to 1983.
  - A 2012 page snapshot notes that past reports exist as PDF or Excel monthly tables. — [EIA STEO archive (e.g. jul98.pdf)](https://www.eia.gov/outlooks/steo/archives/jul98.pdf); [UNT archive of STEO history](https://webarchive.library.unt.edu/eot2008/20090313032847/http://tonto.eia.doe.gov/FTPROOT/forecasting/steohistoryq.htm); [2012 STEO page snapshot](https://webarchive.library.unt.edu/web/20120915151204/http://www.eia.gov/forecasts/steo/outlook.cfm)
- **NOAA CPC.** Gridded monthly verification pages, with forecast, updated-forecast and observation archives and Heidke skill, cover 1995 onward. The Seasonal Drought Outlook archive has per-release verification through 2026. — [CPC monthly verification](https://www.cpc.ncep.noaa.gov/products/predictions/90day/tools/briefing/mon_veri.grid.php); [CPC verification summary](https://www.cpc.ncep.noaa.gov/products/verification/summary/index.php); [Seasonal Drought Outlook archive](https://cpc.ncep.noaa.gov/products/expert_assessment/sdo_archive)
- **M5 (Walmart).** Hierarchical daily unit sales for Walmart stores in CA, TX and WI, with 28-day-ahead accuracy and uncertainty tracks. The R `m5` package (MIT, code only) downloads it. I did not find the data's license text, which is set by the Kaggle competition terms. — [CRAN m5](https://stat.ethz.ch/CRAN/web/packages/m5/index.html); [IIF M5 press release](https://forecasters.org/blog/2020/03/05/press-release-launch-m5-forecasting-competition)

### Inferences
- **Sports recipe (HIGH instance count, LOW–MEDIUM effort).**
  - Goal: "Allocate $100 to one of these 5 matches/outcomes."
  - Context: per-match opening odds from several bookmakers, plus form tables built from prior results. Optional text: match previews (licensing unclear).
  - Utility: realized payoff at the chosen odds.
  - Each round of matches is an independent world: about 38 rounds × 20+ leagues × 25 seasons, i.e. tens of thousands of instances.
  - Caveats: the bookmaker margin makes expected utility negative, so compare against "best implied-probability" and "favourite" baselines. Results are memorizable for famous matches, so use 2025/26 and 2026/27 lower-division matches for post-cutoff evaluation.
  - Needs a new context kind (`odds_table`) and a new ground-truth kind (`bet_payoff`).
- **Energy recipe.**
  - Goal: "A utility/airline chooses a hedging position or fuel contract month" or "choose which fuel to stock."
  - Context: the STEO text of month m plus its tables. Ground truth: realized prices (EIA spot series) at m+3 or m+6.
  - Count: about 400 monthly issues since the 1990s. Text exists, so this maps onto `usda_report` almost 1:1 (report txt + current-price CSV), giving LOW effort.
- **Weather cost-loss recipe.**
  - Goal: "Protect (cost C) or not (loss L)" for a set of regions. Choose which k of N regions to insure or irrigate, or which crop to plant given the CPC 3-month outlook.
  - Context: CPC outlook probabilities as a table, plus the CPC prognostic discussion as text (assumed to exist from prior knowledge, archive not verified).
  - Ground truth: the CPC observation archive since 1995. That gives about 360 monthly issues × many climate divisions, and the outcomes are strongly independent across months.
  - Needs new context and ground-truth kinds (MEDIUM effort).
- **M5 newsvendor recipe.**
  - Goal: "Which 1 of 7 SKUs to promote or stock extra" in a store-week. Utility: realized units × price.
  - Count: 10 stores × ~280 weeks. Tabular only, with no text.
  - Leakage: memorization of individual SKU-week sales is implausible, but everything predates 2017.
- **Prediction-market recipe.**
  - Goal: "Which of these 5 contracts to buy at current price p."
  - Context: market descriptions plus price history. Utility: payoff (1 − p or −p).
  - Thousands of resolved markets fall in 2025–2026, which is post-cutoff.
  - Clusters: markets about the same event are correlated, so group by event.
  - Effort is MEDIUM, because there is no USDA-like text report. News text would have to come from elsewhere.
- **Not researched or not verified in this pass** (listed from prior knowledge, verify before use):
  - ERCOT/CAISO/PJM day-ahead vs real-time prices (public ISO data, e.g. CAISO OASIS).
  - Zillow/Redfin housing indices for "which metro to invest in", with monthly worlds.
  - Box Office Mojo / The Numbers for "which film to back", where scraping ToS is an issue.
  - RMA crop-insurance Summary of Business / cause-of-loss files.
  - MIMIC-IV, which needs PhysioNet credentialing plus a DUA. Its terms may restrict sending data to third-party LLM APIs, so it is likely unsuitable for routerai-hosted models.

### Gaps
- I found no official confirmation of football-data.co.uk coverage numbers or license; the summary came from a third-party page.
- The Odds API pricing for historical data is contradictory across sources.
- The NOAA NBM/NDFD forecast archive and degree-day verification were not found in this pass.
- Whether CPC prognostic-discussion texts are archived for 1995 onward was not verified.
- The M5 data license (Kaggle competition rules) was not verified, and neither were the exact counts (commonly cited as 3,049 items, 10 stores, 2011–2016), since search results conflicted ("30k"/"40k SKUs" refer to series counts).

---

## Q4. Existing datasets pairing text/tabular forecasts with realized outcomes, and leakage methodology

### Takeaway
Several long-running official forecast series already pair a dated forecast with later
realizations: Philadelphia Fed SPF (since 1968), IMF WEO vintages (2007+ via tools, historical
forecasts file), EIA STEO and USDA WASDE. The forecasting-eval literature (ForecastBench, "Pitfalls")
says that backtests on pre-cutoff data leak and that prospective or post-cutoff evaluation is the
gold standard.

### Cited Findings
- **SPF individual forecasts.** Quarterly from 1968:Q4. One ~22.6 MB file was last updated Aug 15 2025. Forecasters are anonymized by ID. Mean, median and dispersion files are also available. Moody's Aaa/Baa history is proprietary and excluded. — [Philadelphia Fed: Individual Forecasts](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/individual-forecasts); [SPF documentation](https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/survey-of-professional-forecasters/spf-documentation.pdf)
- **IMF WEO.**
  - The WEO is now served via IMF Data APIs, and bulk download covers the latest vintage.
  - Vintages from Oct 2025 are in the IMF Data Portal "WEO Vintages" section. Earlier ones are on the IMF Data Support site, and a "Historical WEO Forecasts" file continues.
  - The Python `weo` package covers vintages back to 2007, and R `readimf` fetches past vintages without a key.
  - A community Mendeley panel lists 41 vintages from Sep 2006 to Oct 2026 for 200 economies. It is not an IMF product. — [IMF WEO Database Transition Guide](https://data.imf.org/-/media/iData/External-Storage/Documents/DDAF479A0D474D01AA7E1B8435396BFD/en/WEO_Database_Transition_Guide.pdf); [pypi weo](https://pypi.org/project/weo); [Mendeley panel](https://data.mendeley.com/datasets/259h4x738v)
- **ForecastBench (ICLR 2025).** About 1,000 auto-generated questions that resolve after scoring, to avoid leakage. Expert forecasters beat the top LLM (p < 0.001). — [ForecastBench ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/ea74e45a229dac70b5b63b28d8934db6-Abstract-Conference.html)
- **"Pitfalls in Evaluating LM Forecasters" (arXiv 2506.00723).** Backtesting leaks through hindsight-selected questions, wrong date metadata, and retrieval systems trained on future data. Date-restricted retrieval is unreliable. — [arXiv 2506.00723](https://arxiv.org/html/2506.00723v1)
- arXiv 2601.13717 argues that retrospective evaluation on already-resolved events is compromised by training exposure and recommends prospective evaluation. — [arXiv 2601.13717](https://arxiv.org/pdf/2601.13717)

### Inferences
- **SPF/WEO decision recipe.** Example: "A treasurer chooses among 5 currencies/countries' bonds, or a firm chooses which of N country markets to expand into."
  - Context: the WEO text chapter plus the vintage table. Utility: realized GDP growth or inflation from a later vintage.
  - Count: about 40 vintages × 200 countries. Countries within a vintage are correlated, so cluster by vintage.
  - It maps onto `usda_report`. The "statistics" CSV becomes current-year country stats, and ground truth needs a custom scalar (realized growth) instead of yield × price (small new ground-truth kind).
- **General leakage protocol for all domains.**
  - (i) Make the headline split = worlds whose outcome realized after the model's cutoff (2025-H2–2026 for current models).
  - (ii) Report pre-cutoff worlds separately as a memorization probe.
  - (iii) Never rely on date-restricted retrieval.
  - (iv) Select worlds by a fixed rule (every month, every season) rather than by hindsight, because "interesting" years leak.
  - (v) Cluster CIs by realization date.

### Gaps
- I did not find a public dataset of analyst research reports paired with realized EPS that is free. I/B/E/S and Refinitiv are subscription-only, and this was not researched further.
- Fed Greenbook/Tealbook forecasts (5-year release lag, Philadelphia Fed) were not checked in this pass.

---

## Q5. Construction recipes ranked by instances, effort and leakage control (synthesis)

### Takeaway
Cheapest path to many realizations in the current codebase:
1. Monthly rolling stocks: ~170 worlds, zero code.
2. Multi-year × multi-state USDA fruit: ~25–30 independent years, low code, data-wrangling heavy.
3. WASDE field-crops: ~50 years.
4. EIA STEO energy: ~400 months, text + table, reuses `usda_report`.

New context kinds would unlock sports odds, prediction markets and NOAA cost-loss, each with thousands of post-cutoff instances.

### Cited Findings
- The existing context/ground-truth shapes are as described in the header and were read from `DeLLMa/src/dellma/context.py` and `ground_truth.py` (local codebase, no URL).
- Fruit Outlook covers 1995–2025 ([ESMIS](https://esmis.nal.usda.gov/publication/fruit-and-tree-nuts-outlook)). NASS state stats come via the API ([Quick Stats](https://quickstats.nass.usda.gov/api)). WASDE has been monthly since 1973 ([Wikipedia](https://en.wikipedia.org/wiki/World_Agricultural_Supply_and_Demand_Estimates)). STEO archive PDFs exist from the 1980s–90s ([EIA](https://www.eia.gov/outlooks/steo/archives/jul98.pdf)). Post-cutoff stocks windows follow the precedent of [StockBench](https://arxiv.org/pdf/2510.02209v1).

### Inferences
| Domain / recipe | Independent worlds (cluster) | Instances | Text context | Post-cutoff possible | Codebase effort |
|---|---|---|---|---|---|
| Stocks, monthly rolling (fixed or sampled 7-ticker menus) | ~170 months 2012–2026 | ~170 × 120 subsets | No (prices only); FNSPID to 2023, EDGAR any date | Yes (2025–26 months) | None (YAML loop) |
| CA fruit, FTS report → next season | ~25–29 years | × states × menus | Yes (FTS PDF→txt) | Partially (2025 crop) | Low (data scripts) |
| Field crops, WASDE → state yield × MY price | ~50 years (× monthly issues) | × ~10 states | Yes (WASDE txt) | 2025 crop realized 2026 | Low |
| Energy, STEO → realized fuel prices | ~400 monthly issues | × fuels/regions | Yes (PDF) | Yes | Low–Medium (new GT kind) |
| Macro, SPF/WEO vintages → realized macro | ~230 SPF quarters / ~40 WEO vintages | × variables/countries | WEO text chapters; SPF tables | Oct 2025 / Apr 2026 vintages, partly | Medium |
| Sports, odds → match results | ~1,000 round-weeks/yr | tens of thousands | Odds tables (text previews: licensing unclear) | Yes (2025/26 season) | Medium (new context + GT) |
| Prediction markets (Kalshi/Polymarket) | thousands of events | many | Market rules text + prices | Yes | Medium |
| NOAA CPC outlook → observed anomaly (cost-loss) | ~360 months since 1995 | × climate divisions | Outlook maps/probabilities; discussions (unverified) | Yes | Medium |
| M5 newsvendor | ~280 weeks × 10 stores | many | No | No (2011–2016) | Medium |

- **Statistical note.** With independent worlds W and per-world argmax accuracy or regret, the CI width scales as 1/√W, not 1/√(#subsets). DeLLMa's 120 subsets of 7 products inside one world give W = 1. For 25 fruit years the gain is about √25 = 5× narrower CIs relative to the between-world variance. For 170 stock months it is about 13×.

### Gaps
- I did not measure per-source extraction quality (PDF→txt for 1990s scans) or the token length of reports versus model context limits.
- Licensing for redistributing derived benchmark files (sports CSVs, M5, FNSPID) needs per-source confirmation. USDA, EIA, NOAA, SEC and the Fed are US-government or public data, generally unrestricted, but the NASS API ToS forbids implying endorsement.
