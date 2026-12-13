# Change log

Every change the nightly review proposes, with the reason, the test result and whether it
was kept. One variable at a time. Newest at the bottom.

## 2026-12-13: initial settings (v1)

- Placeholder opening-range breakout strategy, risk settings as agreed with Nil:
  $100 risk per trade, lock in $75 once a trade is up $100 then trail by 1 ATR, flat by
  15:55 ET, 1% daily loss stop, 10% drawdown halt.

## 2026-12-13: exits let winners run (v1, before any trading)

- Nil asked that winners run instead of hitting a fixed level mid-move, without taking much risk.
- Replaced "lock in $75 at +$100, trail by 1 ATR" with: breakeven + $10 at +$100, then a swing-low
  trail (3 bars, 0.2 ATR buffer), and a 50% giveback cap past +$300. No profit target.
- Not tested on real data yet (none collected). See trade-management/exits.md.
