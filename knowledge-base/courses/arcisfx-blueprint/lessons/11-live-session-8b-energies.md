# Lesson 11 — Live Session 8(b): Energies (natural gas, crude, uranium) (~1h)

Source: ArcisFX Swing Trading Blueprint, live session over a long Google Doc handout on energy markets, with embedded TradingView charts (natural gas continuous futures daily with RSI, uranium ETF URA weekly with 50/200 SMAs). Notes from on-screen frames only. **Most relevant lesson so far for UNG.**

## How energy markets behave (his view)
- **Range-bound:** energies oscillate inside historic ranges (production costs, geopolitics, consumption). They don't trend up long term like equity indices.
- **Neutral-to-bearish bias:** don't treat every market as "always goes up". Commodities have long sideways or falling periods (oversupply, storage surplus, weak demand). Spikes in crises or demand peaks tend to revert once conditions normalise.
- **US dollar:** a strong dollar pushes energy prices down. Include the dollar index (DXY) in analysis.
- Economic data (inflation releases shown next to a natural gas 4H chart) moves price.

## Long-term chart reading
- **Natural gas:** weekly and monthly charts for direction and historical S/R; very volatile; long trend lines mark reversal zones; long consolidations can precede sharp **seasonal breakouts, especially in colder months**; be cautious of false breakouts and confirm with volume.
- **Oil (WTI, Brent):** weekly/monthly pivots and past reactions to news; very sensitive to geopolitical news; overlay **50/200 moving averages** for trend.
- **Uranium (URA, UEC):** lower liquidity, slow trends with sudden sharp spikes; watch nuclear policy and supply news.

## Trading ranged markets
- **Mean reversion:** trade when price nears the edges of its range and shows reversal; confirm with Bollinger Bands and volume.
- **Counter-trend:** fade overextended moves using Bollinger Bands and RSI; look for reversal candlesticks after price hits a Bollinger extreme; a volume spike that then tapers can signal exhaustion.
- **Bollinger "3rd pierce" strategy:** the third pierce of a band can mark a high-probability reversal; widening to 2.5 or 3 standard deviations flags extremes.
- Classic patterns (triangles, wedges, megaphone), simple 3- and 5-wave Elliott structures, and **BOPB (Breakout of the Pattern and PullBack):** enter after a breakout confirms and price retraces to the breakout level.
- Multi-timeframe: daily/4H for direction, hourly for entries.

## COT for energies
- Large commercial short positions can come before tops; heavy long positions often mark bottoms. Watch **changes** in net positions, not absolute levels.
- Natural gas: COT matters around winter and summer peak seasons; extreme non-commercial net long/short suggests a reversal is near.
- Crude: commercial positioning follows geopolitical/economic events; speculative extremes are prone to reversal.
- Example COT numbers were shown for natural gas (commercials, producers, managed money changes); not copied.

## ETFs vs front-month futures (directly relevant to UNG)
- **Continuous ETFs (e.g. UNG):** roll futures in the background. Pros: easy, liquid, no margin calls or manual rollover. Cons: **tracking error** — because of rolling, the ETF may not follow the commodity price, especially over longer periods.
- **Front-month futures:** direct exposure and leverage, but monthly rollover costs, leverage risk, margin.
- **Monthly roll:** costs or gains depend on **contango** (negative roll yield) vs **backwardation** (positive roll yield).

## His 7-step process for an energy trade
1. Check the COT report (weekly positions; extremes or sudden shifts).
2. Assess market structure (contango/backwardation; futures curve).
3. Technical analysis (S/R, Bollinger 3rd pierce, chart patterns, BOPB, multi-timeframe).
4. Seasonal context (winter/summer demand).
5. Plan entry (candlestick patterns or divergences) and exits (profit targets and stop-loss levels).
6. Manage roll risk if in futures.
7. Integrate COT: align with its bias; be ready to switch if positioning changes suddenly.
- Final takeaway: rely on real-time chart analysis; let technicals guide.

## Codable intraday (for the agent)
- **UNG strategy should be range/mean-reversion first**, not trend-following: fade range edges with Bollinger extremes + RSI + a reversal candle, exit at mid-range; this matches his "energies are range-bound" view and can be tested on 5m/15m bars.
- **Bollinger 3rd pierce:** count band touches in a session; third touch + reversal candle = entry. Codable.
- **BOPB:** breakout of a level, then pullback to it, then enter. Codable and useful for SPY/QQQ too.
- **Volume exhaustion:** volume spike then taper at an extreme.
- **Calendar:** EIA natural gas storage report (Thursdays) and CPI days as no-entry windows or volatility triggers.
- **Tracking error / roll:** irrelevant for intraday (we're flat by the close), but it's a reason buy-and-hold UNG is a weak benchmark — UNG's long-run decay makes "beat buy-and-hold UNG" an easy bar. We should note that in its benchmark.
- **DXY and 50/200 MA trend** as a daily bias filter for UNG/XLE/GLD.

## Swing / multi-day content (flag for Nil)
- Seasonal positioning, COT bias and roll strategy are multi-week ideas. Intraday they only serve as daily bias filters.

## Not captured
- Spoken commentary; some middle sections of the doc.
