# What is price action? 6 aspects to consider

- URL: https://www.brookstradingcourse.com/price-action/what-is-price-action-6-aspects/
- Date: August 30, 2020. Author: Al Brooks. Category: Price Action.
- Citation id: **Brooks site, article: What is price action? 6 aspects to consider**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the page; numbers
  kept as given). About 15 chart images, described in the text, were not seen.
- Status: read.

## Brooks (our paraphrase)
1. **Any representation of price movement** is price action: any instrument, chart type, time frame.
   A daily GE chart, a 1-minute EURUSD chart and a 5-minute gold chart look alike because the same
   people and computers trade them the same way.
2. **Any chart type works**: time, volume (e.g. 300,000 shares a bar), tick (e.g. 500,000 ticks a bar),
   range and daily charts all show the same setups; markets are fractal.
3. **Every tick matters**: market moves are not noise; algorithms track key prices. Support and
   resistance are magnets; the market moves to one and then picks the next. Tight stops mean small risk
   and usually low probability, offset by a large reward. Example: a tight trading range formed a small
   double top **one tick below the day's high**; traders shorted 1 tick below the signal bar, risking
   **5 ticks** for a reward many times larger (a double top lower-high major trend reversal); once the
   market trended down, the odds of lower prices rose, and a big bear trend bar confirmed it.
4. **Price action reflects human behaviour**, which has not changed; about **75%** of trading is
   automated and the patterns are the same. A 1929 monthly Dow chart looks modern. Trading is hard but
   possible; not zero-sum over the long run because the economy grows (the stock market holds about
   **10×** the dollars of the 1987 crash), but essentially zero-sum over a few weeks. Candlestick
   patterns and indicators promise secrets; indicators lower a trader's chances and hide what the
   market is doing.
5. **What professionals use**: support and resistance, channels, momentum, prior highs and lows,
   trend lines; whether a trend is strong or the market is in a range; higher highs/lows vs lower
   highs/lows; buying and selling pressure; probability, risk, reward; stop placement and profit taking.
   Examples: reversal lines drawn after two reversals; buy above a bull bar closing near its high after a
   reversal up from a double bottom or wedge sell-off (sell the mirror); the **double top bear flag** is
   common, reliable and often missed; time often matters more than price, and a series of trend bars one
   way shows which side is winning.
6. **Market inertia**: markets tend to keep doing what they are doing. The **80% rule**: **80%** of
   attempts to reverse a trend fail, and **80%** of attempts to break out of a trading range fail.
   Traders betting against inertia are wrong about 80% of the time; successful traders bet against
   them: buy reversal attempts in bull trends (they become bull flags), sell bottoms in bear trends
   (they become bear flags), and buy low / sell high / scalp in trading ranges.

## Ours
- The 80% rule is already measurements #9 (first reversal in a trend fails) and #10 (range breakout
  attempts fail) in rules.md; trading it is B8b (buy above a bear reversal bar in a strong bull),
  F10, B40 and F80. No new rule from aspect 6.
- The double top bear flag is rules.md B4b.
- The one new, codeable example is the micro double top at the day's high inside a tight range
  (aspect 3): tiny risk, low probability, big reward. It clashes with F81, which blocks stop entries in
  a tight trading range; Brooks's own text holds both views (tight ranges are bad for stop entries,
  yet this example is a stop-entry short at the range's top), so test A10 with F81 switched off.

## Candidate rules (untested)
**A10. Micro double top in a tight range at the day's high.** Untested.
- Basis (Brooks): a tight trading range formed a small double top one tick below the day's high;
  short 1 tick below the signal bar, risking 5 ticks for a much bigger reward.
- Rule (bear side): a tight trading range is on (TTR, rules.md section 1) and its high is within
  0.1 × R20 (O) of the day's high; two bars within 3 bars of each other with highs within 0.1 × R20 (O)
  (a micro double top); the later bar, or the next one, is a bear signal bar (bear close) → sell stop
  1 tick below it.
- Stop: 1 tick above the higher of the two highs. Target: swing exits, X55 (scale-out) or 3R (O);
  variant hold to 15:55 with the X41 trail.
- Mirror at the day's low. Runs with F81 off (stated conflict). Overlap: B54 (micro double top in a
  spike), B4 (full double top).
