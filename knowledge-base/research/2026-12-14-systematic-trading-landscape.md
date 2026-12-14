# What the best systematic traders actually do, and what the research says

Read: Dec 14 2026, before the first paper session. Asked for by Nil (Dec 13, 11:23 PM CT):
"let's evaluate the best hedge funds or individual people's systems that we can find details
for... and design a system to continually make this feedback loop easy, fast and deterministic
for agents to refer to... University research papers can also be helpful."

Companion page: `2026-12-14-decision-and-feedback-loop-design.md` (the design that comes out of this).

**Sources rule.** Only legally and publicly available material is used here: peer-reviewed papers,
SSRN/arXiv working papers, books, fund research pages, interviews and open-source code. No leaked,
stolen or proprietary material was looked for or used.

**How to read this page.** For each source: what they actually do, what is *evidenced* (audited
numbers, peer review, independent replication) versus *claimed* (marketing, the author's own
backtest), and what we can use at our size ($100k paper, 8 ETFs, 5-minute bars, AWS Lambda).

---

## 1. The short version

1. **Nobody successful trades on judgement in the moment.** Every firm with a public record
   (Renaissance, AQR, Man AHL, Winton, the Turtles, Carver) runs fixed, written rules; people and
   research change the rules slowly, offline, with evidence. That is already our design
   ("AI proposes, code decides"). The gap is in *how* we decide a rule change is real.
2. **Intraday edges in index ETFs exist but are small.** The best-documented ones are
   (a) *market intraday momentum*: the day's move so far predicts the last 30 minutes, strongest
   when options dealers are short gamma; and (b) *opening-range breakout*: the first candle carries a
   small directional signal, worth about 0.1 R before costs in one independent replication. Both
   are easily eaten by costs and by fitting.
3. **The biggest danger to us is overfitting, not a missing indicator.** Published anomalies lose
   about a quarter of their return out of sample and over half after publication. Our validator
   tests on 60 days with as few as 20 trades; that is too thin to tell skill from luck. We already
   pay for ten years of SIP history and do not use it.
4. **Most day traders lose.** 97% of Brazilian day traders who kept at it for 300+ days lost money.
   That is the base rate a new intraday rule has to beat, and why every rule must prove itself
   against a "random entry, same exits" benchmark.
5. **LLMs belong offline.** The published LLM trading agents show short, small backtests; LLMs also
   carry market knowledge from training that leaks into backtests. Using the LLM to *propose*
   rules and plain code to *decide* is the right split.

---

## 2. Firms

### Renaissance Technologies (Medallion)
- **What they do (public accounts):** short-horizon statistical trading across many markets; many
  small, weak signals combined in one model; obsessive data cleaning; heavy leverage; no human
  override of the model. Robert Mercer's widely quoted line (Zuckerman, *The Man Who Solved the
  Market*, 2019): they are right about 50.75% of the time, on a huge number of trades.
- **Evidenced:** Medallion's returns are documented far beyond marketing: Bradford Cornell's
  *Medallion Fund: The Ultimate Counterexample?* (Journal of Portfolio Management, 2020) measures
  about 63% a year gross compound for 1988-2018, which standard risk models cannot explain;
  Zuckerman reports about 39% a year after fees. Method details are *not* public.
- **Usable for us:** the *process*, not the signals. (1) One engine, one set of rules, no
  discretionary overrides. (2) A tiny edge repeated many times with strict cost control beats a big
  edge found rarely. (3) Data quality first: bad bars make bad rules.
- **Not usable:** their scale, leverage, data and execution. We cannot copy a 50.75% edge; at our
  costs we need a bigger edge per trade or more selective trades.

### AQR Capital Management
- **What they do:** publishes much of its research. Core intraday-relevant work is on trend
  (time-series momentum) and volatility scaling.
- **Evidenced (peer reviewed):** Moskowitz, Ooi & Pedersen, *Time Series Momentum* (JFE 2012):
  an asset's past 12-month return predicts its next month across 58 futures. Hurst, Ooi & Pedersen,
  *A Century of Evidence on Trend-Following Investing* (2017): trend worked in every decade since
  1880 across asset classes. These are daily-to-monthly horizons, not intraday.
- **Usable for us:** the multi-day trend filter we already have for commodities (3/8-day EMA) is in
  this family. Supports keeping trades in the direction of the multi-day trend and judging each ETF
  separately.

### Man AHL, Winton (London trend-following CTAs)
- **What they do:** diversified, rule-based trend following on futures, volatility-scaled position
  sizes, a research process with formal out-of-sample testing. Man's research arm and academic
  board (Campbell Harvey among them) publish on backtest overfitting.
- **Evidenced:** long audited track records (decades); method principles published, exact rules not.
  Harvey & Liu, *Backtesting* (JPM 2015) and Harvey, Liu & Zhu (RFS 2016) argue a new trading
  signal needs a t-statistic around 3, not 2, because so many have been tried.
- **Usable for us:** (1) size by volatility, not by a fixed share count (we size by stop distance,
  which is close); (2) raise the bar for accepting a new rule as the number of rules tried grows.

### Two Sigma, D. E. Shaw, Citadel, Jane Street
- **Public detail:** engineering culture, data platforms, research infrastructure; no strategy
  rules. Market-making firms (Citadel Securities, Jane Street) earn the spread with sub-millisecond
  speed, which is not open to us.
- **Usable for us:** the infrastructure lesson only: every decision reproducible from logged
  inputs; research and production share one code path (we already share one `Engine` between
  backtest and live).

### Bridgewater (Ray Dalio, *Principles*, 2017)
- **What they do:** write decision criteria down as explicit rules, run them as algorithms beside
  human judgement, and keep a record of every decision and its reasoning so mistakes can be traced.
  "Pain + reflection = progress."
- **Evidenced:** long track record; the decision *process* is public in *Principles*; the models are not.
- **Usable for us:** this is exactly the "deterministic decision table + logged reasoning + nightly
  reflection" loop Nil asked for. Review losses *and* wins for whether the rule was right, not just
  whether the trade made money.

---

## 3. Individual traders with public methods

| Trader | What they do | Evidence | Usable for us |
|---|---|---|---|
| **Richard Dennis's Turtles** (rules published by Curtis Faith, *Way of the Turtle*, 2007) | Fixed breakout entries, volatility (ATR) sizing, fixed exits, no discretion | Real trading record in the 1980s; rules fully public | Proof that ordinary people with complete written rules can execute well. ATR sizing and "every rule written down" |
| **Toby Crabel** (*Day Trading with Short Term Price Patterns and Opening Range Breakout*, 1990; Crabel Capital) | Opening-range breakouts filtered by prior-day range contraction (narrow range days, "NR4/NR7") | Book shows his own statistics; Crabel Capital has run for decades (returns private) | Filter ORB signals by volatility contraction the day before. Testable on our data |
| **Larry Williams** | Volatility breakout: enter when price moves a set fraction of yesterday's range from the open | Won the 1987 Robbins World Cup (audited contest); books give rules | Another ORB variant to test alongside ours |
| **Linda Raschke** (*Street Smarts*, 1995) | A handful of short-term setups with fixed rules (e.g. "Holy Grail" pullback to a 20-EMA in a strong ADX trend) | Long career; setups public; no audited aggregate record | Pullback-in-trend setup for trend days; fits our regime label |
| **Al Brooks** (books + course, Nil owns both) | Bar-by-bar price action on the 5-minute E-mini chart | Very detailed teaching; no audited record | Main source for setup definitions once readable (still blocked on file format) |
| **Robert Carver** (ex-Man AHL; *Systematic Trading*, 2015; open-source `pysystemtrade`) | Continuous "forecasts" from several simple rules, each scaled and capped, combined with fixed weights, volatility-targeted sizing | Rules and code fully public; he publishes his live account results | The closest public model of what we're building: few simple rules, **minimal fitting**, weights set once, changes rare. His forecast scaling (cap at ±20) is a clean deterministic way to combine signals |
| **Kevin Davey** (*Building Winning Algorithmic Trading Systems*, 2014) | Walk-forward testing, Monte Carlo on trade order, incubation (run a new system live on tiny size before trusting it) | Top places in the World Cup trading contest; method public | "Incubation" = our shadow/paper stage. Monte Carlo of trade order to estimate realistic drawdown |
| **Ernest Chan** (*Algorithmic Trading*, 2013) | Mean reversion and momentum on ETFs and futures, with stationarity tests | Books with code; fund records partly public | Intraday mean reversion in ETFs is the natural counterpart for *range* days |
| **Marcos López de Prado** (*Advances in Financial Machine Learning*, 2018) | Triple-barrier labelling of trades, meta-labelling (a second model decides whether to take the primary signal), purged cross-validation, deflated Sharpe ratio | Peer-reviewed papers; ex-head of ML at AQR | The statistical toolkit for our validator (section 5) |

---

## 4. Research on intraday ETF behaviour

| Finding | Source | Evidence | What it means for us |
|---|---|---|---|
| **The day's return so far predicts the last 30 minutes** (SPY: first half-hour predicts last half-hour) | Gao, Han, Li & Zhou, *Market Intraday Momentum*, JFE 2018 | Peer reviewed, 1993-2013; later work finds it weaker in recent years | A late-day continuation rule (enter ~15:30 in the day's direction, flat 15:55) for the equity group. Conflicts with our "no new entries after 15:30" setting; would need its own window |
| **That momentum comes from dealers hedging short gamma**; it is strong on negative-gamma days and absent on positive-gamma days, across 60+ futures, 1974-2020; Sharpe 0.87-1.73 by asset class | Baltussen, Da, Lammers & Martens, *Hedging Demand and Market Intraday Momentum*, JFE 2021 | Peer reviewed, very broad sample | A **gamma regime** input is the single most promising new feature for the equity group. Can be approximated from options data we already receive (section 6) |
| **SPY "noise area" breakout with trailing stops**: enter when price leaves a band around the open set by recent intraday volatility; 19.6% a year, Sharpe 1.33, 2007-2024, net of costs | Zarattini, Aziz & Barbon, *Beat the Market*, Swiss Finance Institute WP 24-97, 2024 | Authors' own backtest, not yet independently replicated in what I found | Strong candidate strategy for SPY/QQQ: deterministic, uses trailing stops like ours, judged against buy-and-hold. Test on 10 years of our own SIP data before trusting the numbers |
| **5-minute opening-range breakout on QQQ** (direction of the first 5-min candle, stop at its other side, target 10 R or the close): 33% alpha a year 2016-2023 | Zarattini & Aziz, *Can Day Trading Really Be Profitable?*, SSRN 4416622, 2023 | Authors' backtest, net of commissions only | Claimed. See next row |
| **Independent replication of that ORB rule**: gross edge reproduces (+0.13 R on Nasdaq, hit rate ~23%), but **net of spread and slippage it is about zero** on index CFDs, 2015-2026; it was negative in 2015-2017 and small out of sample. Beats a random-direction entry by ~0.1 R | Krueger, MQL5 blog, Sep 2026 | Independent but informal (blog, CFD data) | The first candle *does* carry a small signal. On ETFs with a 1-cent spread our costs per R are far lower than on CFDs, so the edge may survive for us, but only a test on our own data will say. Adopt his **random-direction benchmark** as a standard test |
| **The equity premium is earned overnight, not intraday**; intraday and overnight returns pull in opposite directions | Lou, Polk & Skouras, *A Tug of War*, JFE 2019; Cliff, Cooper & Gulen 2008 | Peer reviewed | Intraday long-only SPY has little drift to ride. Our flat-by-close rule gives up that premium by design; the overnight shadow test should measure exactly this |
| **Volatility clusters; scaling exposure down when recent volatility is high improves risk-adjusted returns** | Moreira & Muir, *Volatility-Managed Portfolios*, JF 2017 | Peer reviewed (with later debate about out-of-sample strength) | Supports the sit-out filter's logic in reverse: on very high-volatility days, smaller size; on dead days, sit out |
| **Half-hour seasonality**: a stock's return in a given half-hour tends to repeat at the same time on later days | Heston, Korajczyk & Sadka, JF 2010 | Peer reviewed | Time-of-day is a legitimate feature; keep "minutes since open" in the feature set |

## 5. Research on not fooling ourselves

| Finding | Source | What it means for us |
|---|---|---|
| Published return predictors lose about **26% out of sample and 58% after publication** (97 predictors) | McLean & Pontiff, JF 2016 | Expect any backtest number, ours or a paper's, to shrink by half live |
| **Probability of backtest overfitting (PBO)**: split history into blocks, try every in/out-of-sample combination (CSCV), count how often the in-sample winner ranks below median out of sample | Bailey, Borwein, López de Prado & Zhu, J. Computational Finance 2017 | A deterministic, cheap test to run on every candidate set. Reject when PBO > 0.2 |
| **Deflated Sharpe ratio**: adjusts a Sharpe for the number of variants tried, short samples and fat tails | Bailey & López de Prado, JPM 2014 | Needs a **register of every variant ever tested**. We don't keep one yet |
| A new signal needs t ≈ 3 given how many have been tried | Harvey, Liu & Zhu, RFS 2016 | Raises the bar as our trial count grows |
| Persistent day traders: **97% lost money**; 0.4% earned more than a bank teller | Chague, De-Losso & Giovannetti, *Day Trading for a Living?*, 2019 (Brazil, 2013-2015) | Base rate. Also Barber, Lee, Liu & Odean (Taiwan): under 1% of day traders profit predictably |
| White's Reality Check (2000), Hansen's SPA test (2005) | Econometrica | Formal tests for "best of many strategies"; heavier than PBO, optional |
| Detecting a strategy that has stopped working: CUSUM (Page 1954), sequential probability ratio test (Wald 1945) | Classic statistics | Deterministic, cheap "retire this rule" alarms on the live R-multiple stream |

## 6. LLM trading agents

| Source | What it shows | Evidence |
|---|---|---|
| *TradingAgents* (Xiao et al., arXiv 2412.20138, ICML 2025 workshop) | Analyst, bull/bear researcher, trader and risk-manager LLM agents debating a trade | Short backtest on a handful of large stocks; claims beat simple baselines. Not evidence of a durable edge |
| Glasserman & Lin, arXiv 2309.17322 | An LLM's own knowledge of a company distorts its reading of news ("distraction"); anonymising names fixed it | Careful study. Lesson: an LLM's opinion about an ETF carries hidden training knowledge; never let it be a live input and never backtest with it |
| Hermes Agent videos Nil shared (Dec 12) | Self-improving agent demos | Unverified claims (already noted) |

**Conclusion:** our split is the one the evidence supports. The LLM reads, summarises, proposes and
critiques overnight. Code computes features, applies versioned rules, gates risk and decides.

---

## 7. What this changes for us (feeds the design page)

1. **Use the history we already pay for.** Algo Trader Plus includes unrestricted SIP history since
   2016. Validate every rule on years, not 60 days, with walk-forward splits.
2. **Every rule must beat "random entry, same exits"** and buy-and-hold of its own ETF, net of the
   real spread.
3. **Keep a trial register** so the deflated Sharpe and PBO are honest.
4. **First real strategies to test, in order of evidence:** SPY/QQQ noise-area momentum (Zarattini
   et al.); late-day intraday momentum with a gamma regime flag (Gao et al.; Baltussen et al.);
   5-minute ORB vs our 15-minute placeholder, with Crabel's narrow-range filter; Raschke pullback for
   trend days; intraday mean reversion for range days (Chan).
5. **Gamma regime as a feature.** Dealer gamma can be approximated from options open interest and
   greeks. Alpaca's Algo Trader Plus already includes the OPRA options feed (confirmed on Alpaca's
   market data page, Dec 14), so a first version may need no new subscription. To check when built.

## Sources (all public)
- Cornell, Medallion Fund: The Ultimate Counterexample? (JPM 2020), summary: https://www.cxoadvisory.com/investing-expertise/proof-of-superior-investment-expertise/
- AQR, A Century of Evidence on Trend-Following Investing: https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing
- Gao, Han, Li & Zhou, Market Intraday Momentum (JFE 2018): https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- Baltussen et al., Hedging Demand and Market Intraday Momentum (JFE 2021): https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/ and summary https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/
- Zarattini, Aziz & Barbon, Beat the Market (SFI 24-97): https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- Zarattini & Aziz, Can Day Trading Really Be Profitable? (SSRN 4416622): https://papers.ssrn.com/abstract=4416622
- ORB replication, gross vs net: https://www.mql5.com/en/blogs/post/776235
- Lou, Polk & Skouras, A Tug of War (JFE 2019): https://personal.lse.ac.uk/polk/research/TugOfWar.pdf
- Moreira & Muir, Volatility Managed Portfolios: https://www.nber.org/papers/w22208
- McLean & Pontiff, summary: https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary
- Bailey et al., The Probability of Backtest Overfitting: https://papers.ssrn.com/abstract=2326253
- Bailey & López de Prado, The Deflated Sharpe Ratio: https://papers.ssrn.com/abstract=2460551
- Chague, De-Losso & Giovannetti, Day Trading for a Living?: https://ideas.repec.org/p/fgv/eesptd/525.html
- Glasserman & Lin, look-ahead bias in GPT sentiment: https://arxiv.org/abs/2309.17322
- TradingAgents: https://arxiv.org/abs/2412.20138
- Carver, pysystemtrade: https://qoppac.blogspot.com/p/pysystemtrade.html
- Books (not linked): Zuckerman 2019; Dalio, Principles 2017; Faith, Way of the Turtle 2007; Crabel 1990; Raschke & Connors, Street Smarts 1995; Carver, Systematic Trading 2015; Davey 2014; Chan 2013; López de Prado 2018.
