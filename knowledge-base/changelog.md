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

## 2026-12-13: per-instrument groups and multi-agent review (settings schema 2, before any trading)

- Nil asked for each kind of ETF to have its own strategies and benchmark, and for a multi-agent
  setup so no single model can hallucinate or take risk unchecked.
- ETFs are now in three groups (equity_index, sectors, commodities), each with its own exits,
  sizing and strategies; UNG trades at half risk. Each ETF is compared with its own buy-and-hold.
- Review: analyst, strategist and critic (separate AI calls) propose; a plain-code validator
  checks the evidence, honours vetoes and tests on held-back days; accepted changes are signed.
  A deterministic risk gate checks every order. See docs/ARCHITECTURE.md.

## 2026-12-13: TradingView alerts can send trades (off by default)

- Nil has a paid TradingView plan and asked for a webhook bridge.
- New strategy slot `tradingview`, off in every group; only a named person can turn it on.
  Alerts are checked (sender address, passphrase, our ETFs only), recorded, queued, then sized by
  the engine and checked by the risk gate like any signal. See strategies/tradingview/.

## 2026-12-14: fill buffer (Nil: "Add the buffer")

- Sizing allows for a fill max(0.15 ATR, 2 cents) a share worse, so risk at the fill stays within $100.
- Why: about 4% of past trades risked $106-117. Rule page: rules/fill-buffer.md.
- Past-data check tightened to any trade over the budget; results version 3 (redone overnight).
