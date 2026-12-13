# Lesson 13 — Live Session 10: Putting it all Together (53:04)

Source: ArcisFX Swing Trading Blueprint, live session over a Google Doc "Putting it All Together – Practical Application of the Swing Trading Blueprint", plus a TradingView search for a community "Market Structure Break & Order Block" indicator and the MyFXBook economic calendar. Notes from on-screen frames only. **This is the closest thing to a full written statement of his system.**

## 1. Environment
- Reliable computer, dual monitors, fast internet, optional backup power.
- Broker linked to a platform (MT4/MT5/TradingView). He uses BlackBull or Pepperstone (forex/CFD brokers).
- TradingView with: **moving averages 50, 100, 200 SMA**; Fibonacci; Bollinger Bands; stochastic/RSI. Save templates.
- News: MyFXBook calendar, Barchart, Investopedia.

## 2. Charts and indicators
- **Weekly:** long-term direction and major S/R.
- **Daily and 4H:** confirm medium-term trend; find actionable setups.
- **1H:** refine entries and exits.
- MAs 50/100/200 SMA for trend and dynamic S/R; Fib 38.2/50/61.8/78.6; Bollinger at 2.5 or 3 deviations for extremes; stochastic/RSI divergence and overbought/oversold for confirmation.
- (Lesson 9's checklist listed 20/50/100/200; here only 50/100/200 SMA. The fourth MA on his charts is probably the 20; lesson 31 should settle it.)
- He uses a community TradingView "Market Structure Break & Order Block" indicator to mark MSBs and order blocks.

## 3. Pre-trading analysis
- Weekly: long-term trends and significant levels; mark zones that line up with daily/4H setups.
- Daily/4H: trend via price action and MAs; patterns (channels, triangles, head-and-shoulders, flags).
- Economic calendar (MyFXBook) for high-impact events; COT for institutional sentiment.

## 4. (Section not captured.)

## 5. Trading plan
- Spread across forex, stocks, commodities and crypto; avoid stacking trades in correlated markets; capture lagging instruments within a sector.
- Weekly for context, daily/4H for setups.
- Risk: define risk limits, your hedging approach, and set "lines in the sand" (invalidation levels).
- Entries via **BOPB** (breakout of pattern + pullback) or candlestick confirmation; set clear invalidation levels **before** entering.

## 6. Execute
- Entry timing on **4H and 1H**.
- Combine indicators such as a **moving-average crossover (e.g. 5/13)** with candlestick patterns such as engulfing or "The Triple Surge" (a named pattern, not defined here).
- Place the trade and immediately set (or mentally note) stop-loss and take-profit, or plan a hedge.

## 7. Manage
- Hedge correlated trades (e.g. long EUR/USD + short USD/CHF); hedge sector laggards.
- Uses hedging instead of a stop loss (example: if a long dips below a key level, open a short hedge; remove it once price stabilises).
- TradingView alerts at key levels.
- **Trailing stops:** move the stop to lock in profit as the trade moves in your favour; **take partial profits at Fibonacci extensions or Bollinger Band reversals.**

## 8. Exit
- Exit at predefined take-profit or when the setup is invalidated.
- With hedges: reduce the hedge as the main position moves toward target.

## 9. Reflect and refine
- Journal every trade (including reasons for hedging/exiting); review failed setups; refine from lessons and changing conditions.

## Codable intraday (for the agent)
- The structure maps cleanly onto our pipeline at smaller timeframes:
  - Higher timeframe (his weekly → our daily) for bias and levels.
  - Setup timeframe (his daily/4H → our 15m/1H) for trend and patterns.
  - Entry timeframe (his 1H → our 1m/5m) for precise entries.
- **Concrete entry rule to test:** EMA 5/13 crossover on the entry timeframe, confirmed by an engulfing candle, in the direction of the higher-timeframe trend (50/100/200 SMA alignment), near a level.
- **BOPB** entry with invalidation set before entry → our fixed $100 stop.
- **Trailing stop + partial profit at Fib extension (1.272/1.618) or Bollinger reversal** matches Nil's "trail once ahead" rule.
- Correlation rule: don't stack the same bet (e.g. long SPY + QQQ + XLK at once counts as one big long). Good for the risk gate: cap correlated exposure.
- Journal fields match our nightly review.

## Swing / multi-day content and conflicts (flag for Nil)
- The timeframes (weekly/daily/4H/1H) and hedging-instead-of-stops are swing methods. Intraday use means shifting every timeframe down a level; hedging doesn't fit our hard stops.

## Not captured
- Section 4 of the doc; spoken commentary.
