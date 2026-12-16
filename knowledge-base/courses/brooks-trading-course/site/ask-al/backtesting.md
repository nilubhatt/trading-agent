# Ask Al: Backtesting

- URL: https://www.brookstradingcourse.com/ask-al/backtesting/
- Date: August 2, 2015 (trading-room Q&A, March 17, 2015)
- Citation id: "Brooks site, Ask Al: Backtesting"
- Read as text on the public site, Dec 16 2026.

## Questions and Al's answers

**Q1. Is backtesting the first step to profitability?** [beginners, indicators, other]
"Horrible advice." Backtesting is far more mathematically involved than most backtesters understand; most TradeStation/eSignal/MetaTrader results fool their makers (not on purpose); "You will lose money if you backtest ideas and trade those ideas." Hedge funds and HFT firms pay physicists and mathematicians $300,000-500,000 a year to backtest; workable ideas are found already; firms run thousands of algorithms and drop them after two or three days, switching between range and trend programs; a golden goose is copied by 50 traders within about two days. He did over 10,000 hours of backtesting and concluded he can't make money from backtested ideas because of too many exceptions (were the prior two bars big bear bars closing below their midpoints; is the range 50% bigger than average; is the moving-average slope about 20; higher timeframes). Simple rules (buy above the high when the open bar closes above its midpoint; trade after five consecutive bull bars) break down. Learn to read the market: draw channel and trend lines, spot lower-low major trend reversals. Backtesting is "more recreation than it is on an occupation".

**Comment Q. Futures term structure plus mean reversion?** [markets-etfs-stocks, other]
Only Gartman mentions it; no day trader he knows uses it; he might check it if holding crude or corn for weeks.

## Ours (interpretation, not Brooks)
- This page is a direct caution against our project's method. It does not forbid research, but it lists the failure modes we must guard against: overfitting to exceptions, regime switching every few days, and edges arbitraged away. Our trial counting (rules.md section 8), out-of-sample periods, per-quarter stability (QB5) and cost gates are the response; claims should be stated as "survived these tests", not "works".

## Candidate rules
- None (methodology warning; see QB5).
