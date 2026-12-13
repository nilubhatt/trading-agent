# Lesson 8 — Live Session 5: Advanced Indicator Analysis (59:48)

Source: ArcisFX Swing Trading Blueprint, live session over an 11-page handout ("Advanced Indicator Analysis"), then a live gold daily chart with RSI and stochastic panels. Notes from on-screen frames only.

## Core idea: divergence first, oscillator timing second
- His claim: relying only on overbought/oversold readings is risky in trends. Institutions instead look for **divergence** (price and oscillator disagree) on **longer-term charts** to spot weakening momentum, then **time the entry** with overbought/oversold readings on **shorter-term charts**, at **key levels** (S/R, trend lines, Fibonacci).
- Handout cites Tushar Chande (co-developer of Stochastic RSI, "The New Technical Trader"): overbought in a strong trend may mean momentum, not reversal. It also cites a 2007 paper (Sweeney and Lee, title shown on screen) saying selling on overbought underperforms in strong trends; use oscillators as a timing tool in the direction of the trend. (We have not verified these citations.)
- Final thought on screen: patience; wait for the short-term oscillator to confirm on top of the long-term divergence.

## Indicators and exact settings shown
| Indicator | Setting | Use |
|---|---|---|
| Stochastic | **14 / 7 / 3** | Divergence on daily/weekly; timing on 1H/4H overbought/oversold |
| RSI | **14** period, 70/30 | Divergence on daily/weekly (bearish: price higher high, RSI lower high; bullish: price lower low, RSI higher low); then wait for 1H RSI oversold (for longs) before entering |
| MACD | 12 / 26 EMAs (signal not shown) | Divergence on daily/weekly for swing reversals |
| Bollinger Bands | 2 standard deviations around an MA (length not shown) | Divergence near the upper/lower band adds weight; he says institutions use the "third touch" of a band with divergence to time entries and exits |
| VWMA (volume-weighted MA) | length not shown | Price diverging from VWMA on daily/weekly; then time with 1H stochastic overbought for shorts |

## The setup, as a rule
1. Higher timeframe (daily/weekly): find divergence between price and RSI/stochastic/MACD.
2. It should sit at a key level (S/R zone, trend line, Fib 38.2–78.6, Bollinger band).
3. Lower timeframe (1H or 4H): wait for the oscillator to reach the opposite extreme (oversold for a long, overbought for a short).
4. Enter. (No stop or target rule was shown on screen for this setup.)

## Codable intraday (for the agent)
- Same logic scales down: divergence on 15m/1H, timing on 1m/5m stochastic 14/7/3 or RSI 14, at intraday levels (prior day high/low, opening range, VWAP). All fully codable with pivot detection.
- The "don't fade overbought in a trend" point is a useful filter for any mean-reversion strategy we test.
- VWAP (not VWMA) is the more natural intraday equivalent for ETFs; worth testing both.

## Swing / multi-day content (flag for Nil)
- As taught, divergence is read on daily/weekly charts and the trade is held for a multi-day reversal. Using it intraday means changing timeframes; that's a choice for Nil (see lesson 6 options).

## Not captured
- Spoken commentary; the MACD signal length, Bollinger and VWMA lengths; the last part was a look at his course menu (no trading content).
