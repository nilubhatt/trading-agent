# Lesson 18 — Swing Trading 2nd Live Session Pre-Record (20:29)

Source: ArcisFX Swing Trading Blueprint. Continues the "Full Script: Video 2" PDF from lesson 17 (sections 4 and III.1), with EURUSD daily/4H charts. Notes from on-screen frames only.

## Section 4 (cont.): Horizontal support and resistance
- Support = where price tends to stop falling; resistance = where it tends to stop rising. Candlestick patterns or divergence at these levels raise the odds.
- **Don't enter directly at support/resistance.** Wait for confirmation of a breakout or a reversal. Stop slightly beyond the level.
- Homework: mark major S/R on the daily chart; study failed breaks (fake breakouts) and what warned of them; practise placing stops just beyond S/R zones.
- Chart: EURUSD daily with a purple long-term resistance line (~1.1274), an orange/beige S/R band (~1.10), and horizontal black levels at prior swing points.

## Section III.1: Order blocks and market structure breaks
- **Order block:** a zone where institutions placed large buy/sell orders, creating supply/demand. **How to find one:** a consolidation before a sharp move; **the last bullish (or bearish) candle before the strong move** is the order block. Higher timeframes (4H, daily) are more reliable.
- **Market structure break (MSB):** a break in the sequence of higher highs/lows (uptrend) or lower highs/lows (downtrend) signals a trend change.
- **Don't trade the MSB itself;** wait for a retest or a confirming pattern. Stop near the boundary of the order block (or hedge).
- Chart: EURUSD daily 2022 bottom — after the MSB, a green demand zone (order block) formed at the low; a Fibonacci retracement from the swing low to the MSB high showed the pullback holding in the 0.618–0.786 area before the up-move.

## Next section started: moving averages
- **Confirmed: he uses the 20, 50, 100 and 200 SMA** as dynamic S/R and trend: 20 for short-term trades, 50 for mid-term trends, 100 as strong S/R in larger moves, 200 as the long-term standard institutions watch. (So the four coloured MAs are, most likely, green = 20, red = 50, black = 100, purple = 200.)

## Codable intraday (for the agent)
- **Order block detection:** last opposite-colour candle before an impulse leg (e.g. move > N × ATR in M bars) → zone = that candle's high–low. Entry on first retest, stop beyond the zone. Fully codable.
- **MSB detection:** swing-pivot sequence; MSB when price closes beyond the last swing high (in a downtrend) or low (in an uptrend). Entry only on retest/confirmation.
- **Fib 0.618–0.786 pullback after an MSB** into the order block = a high-quality entry zone, codable.
- **No entries straight at a level; wait for confirmation** (candle close beyond, or reversal candle).
- **20/50/100/200 SMA** set on the setup timeframe as trend filter.

## Swing / multi-day content (flag for Nil)
- Taught on daily/4H. Intraday version means detecting OB/MSB on 5m/15m; whether that holds up is something to backtest.

## Not captured
- Spoken commentary.
