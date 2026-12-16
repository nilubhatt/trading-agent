# Climax-range fade (lead Q60f_5): the rule in plain words

Written Dec 16 2026 for the independent reviewers, from the tested rule. A reviewer who rebuilds the
rule from this page alone should get the same trades. Prices are in dollars, times are New York time.

## Data
- 5-minute bars, regular hours only (09:30 to 16:00), split- and dividend-adjusted. A bar is named by
  its start time; the day has 78 bars (09:30 ... 15:55).
- A day is used only when at least 75 of its 78 bars exist.
- Design years: 2016-01-01 to 2024-12-31. Locked years (looked at once, Dec 16): 2025-01-01 onward.
- ETFs tested: SPY, QQQ, IWM, GLD, UNG, each on its own.

## Measures
- Bar range = high - low.
- Average range at bar i = the mean range of the 20 bars ending with bar i (bar i included). The
  bars run on from the previous sessions into today, so early today the average still uses
  yesterday's bars (fewer than 20 bars in the whole series: the mean of those there are).
- Good bull signal bar: range > 0, |close - open| >= 40% of range, close > open, and
  close - low >= 2/3 of range. Good bear signal bar: the mirror (close < open, high - close >= 2/3 of range).
- A bar may be used as a signal (or as the second bar of the pair below) only if it is today's, it
  starts at or before 14:55, and a later bar exists today. The pair's second bar must also be at
  least the 22nd bar of the whole series (this only matters on the very first days of the data).

## Setup (at most one trade per ETF per day)
1. The climax pair: walk today's bars in time order. Bar j and the bar just before it (j-1; for
   today's first bar that is yesterday's last bar) form a pair when both ranges are at least 2x the
   average range at bar j-2, and their bodies point opposite ways (one close > open, the other
   close < open; a bar with close = open never counts). Stop at the first bar that may not be used
   as a signal. Only the FIRST pair of the day is used; if it leads to no signal, the day has no trade.
2. Pair high = higher high of the two bars; pair low = lower low; middle = (high + low) / 2.
3. The signal: look at the bars 2 to 24 after bar j (j+2 ... j+24), in order, stopping at the
   first bar that may not be used as a signal. The first bar that is either
   - a good bear signal bar whose high is at or above (pair high - 0.25 x average range at that bar):
     SELL signal; or
   - a good bull signal bar whose low is at or below (pair low + 0.25 x average range at that bar):
     BUY signal.
   (If a bar meets the bear test, it is a sell; the bull test is checked only if it does not.)
   If no bar qualifies, no trade that day.

## Orders
- Buy: buy stop at the signal bar's high + $0.01; protective stop at the pair low - $0.01; target
  the middle. Sell: sell stop at the signal bar's low - $0.01; protective stop at pair high + $0.01;
  target the middle.
- The entry order is live during the next bar only. Buy fills if that bar's high >= the trigger, at
  the higher of (trigger + $0.01) and that bar's open. Sell: low <= trigger, at the lower of
  (trigger - $0.01) and the open. No fill: no trade. The entry bar must start before 15:55.
- Skip the trade if entry = stop, or if the target is not beyond the entry in the trade's
  direction (buy: target <= entry; sell: target >= entry).

## Managing the trade (5-minute bars, from the entry bar)
For each bar from the entry bar up to the 15:50 bar:
1. Stop first. Long: the bar's low <= stop -> exit at (stop - $0.01) in the entry bar, or at the
   lower of (stop - $0.01) and the bar's open in a later bar. Short: mirror (high >= stop; exit at
   stop + $0.01, or the higher of that and the open).
2. In the entry bar nothing else is checked.
3. Target. Long: the bar's high >= target + $0.01 -> exit at the higher of the target and the
   bar's open. Short: low <= target - $0.01 -> exit at the lower of the target and the open.
If neither happened, exit at the open of the 15:55 bar.

## Result of a trade
net bps = side x (exit - entry) / entry x 10,000 - cost, side +1 long / -1 short.
cost = 2 x half-spread / entry x 10,000, with half-spread $0.005 for SPY, QQQ, IWM and UNG, and
$0.02 for GLD. Nothing else is charged (no commissions; stop slippage is only the $0.01 above).
