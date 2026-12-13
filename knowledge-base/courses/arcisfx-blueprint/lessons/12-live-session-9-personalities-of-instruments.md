# Lesson 12 — Live Session 9: Personalities of Different Instruments (37:46)

Source: ArcisFX Swing Trading Blueprint, live session over a ~4-page handout ("Trading the Instruments…"), ending with a 6-chart grid (gold, BTC, silver, palladium, COIN, platinum daily). Notes from on-screen frames only.

## General rules for any instrument
1. **Liquidity first:** trade liquid instruments for tighter spreads, better fills and more reliable chart patterns.
2. **Know its volatility:** some swing wildly, some are stable; adjust position size and risk to match.
3. **Correlations:** e.g. the US dollar moves commodities and forex; trade with the bigger picture in mind.
4. **Market hours:** each market has peak times.
5. **Basic fundamentals:** know what drives it (supply/demand, halving for bitcoin, etc.), even though the method is technical.

## Instrument by instrument
- **Softs and grains:** weather- and harvest-driven; seasonal patterns; tariff/export-ban news; big gaps after weekends/holidays; thin liquidity off-hours. Use seasonal charts, crop reports, weather; look for breakouts near harvest/planting news.
- **Stock indices (S&P 500, NASDAQ, FTSE):** very liquid; move with macro events and earnings season; **trend well, especially in strong bull or bear markets.** (Quirks/tips section scrolled past quickly; not captured.)
- **Individual stocks:** driven by company news; popular names overreact; big gap risk around earnings; beware meme-stock pump-and-dumps. Always check the earnings calendar.
- **Forex:** majors stable and liquid, exotics volatile with wide spreads; spikes on central bank and political news; check the economic calendar; trade the London–New York overlap; use Fibonacci retracements to time entries in trends.
- **Precious metals:** rally in uncertainty; tied to the US dollar and interest rates; **gold trends well, silver is more volatile with wild swings**; both react to inflation data and geopolitics. Use 4H and daily for swing trading gold; watch RSI overbought/oversold on smaller timeframes; small metals position as a hedge against stock downturns.
- **Crypto (bitcoin):** very volatile, sentiment/regulation driven; bitcoin leads the rest; extreme weekend volatility; flash crashes — always use stop losses.

## Codable intraday (for the agent)
- Per-instrument personality supports Nil's per-instrument strategy design:
  - **SPY/QQQ/IWM:** trend-following / breakout (his "indices trend well").
  - **GLD:** trend-following with pullback entries; RSI extremes on small timeframes for timing.
  - **UNG/XLE:** range/mean-reversion (lesson 11).
  - **XLK/XLF:** earnings season and macro news (XLF around rate decisions/CPI) as risk windows.
- Volatility-based sizing (ATR) per instrument, consistent with "size UNG smaller".
- Earnings/economic calendar filter again.
- Crypto notes are useful if Nil later adds a crypto ETF (gaps from weekend moves at Monday open).

## Swing / multi-day content (flag for Nil)
- Little conflict; his gold timeframes (4H/daily) are swing, but the personality traits apply intraday.

## Not captured
- Spoken commentary; the indices quirks/tips section.
