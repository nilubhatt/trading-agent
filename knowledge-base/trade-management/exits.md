# Exits: cap the risk, let winners run

Nil's rule (Dec 13, 2026): "upside should maximize .. not be a hard stop in the middle of an
upswing.. but should not take too much risk". So: the loss on a trade is capped near $100, a
winner can't turn into a loser, and there is no profit target or ceiling. $100 is a minimum aim.

Code: `src/trading_agent/trade_manager.py`. Settings live under `risk` in `config/params.json`;
the nightly review may tune them within the ranges below, one at a time.

## The stages

| Stage | When | Where the stop goes |
|---|---|---|
| Initial | entry | the strategy's stop, sized so a hit loses ~`risk_per_trade_usd` ($100) |
| Breakeven | best open profit ≥ `breakeven_trigger_usd` | entry + exit costs + `breakeven_buffer_usd` |
| Trail | best open profit ≥ `trail_start_usd` | follows the move, by `trail_method` |
| Giveback cap | best open profit ≥ `giveback_from_usd` | never gives back more than `max_giveback_pct` of the best profit |

At each bar the stop goes to the most protective of the active levels, and it only ever moves in
the trade's favour. The trade also ends if the strategy says the setup is gone, or at 15:55 ET.

## Trail methods

- `swing` (default): below the lowest low of the last `swing_lookback_bars` 5-minute bars (above
  the highest high for shorts), minus `swing_buffer_atr` × ATR. A normal pullback that holds
  above the last swing low keeps the trade; a break of structure ends it.
- `atr`: `trail_atr_mult` × ATR behind the best price since entry.
- `wider`: whichever of swing and ATR gives more room (lets winners run, gives back more).
- `tighter`: whichever protects more profit (less room, keeps more).

## Settings

| Setting | Default | Range | What it does |
|---|---|---|---|
| `breakeven_trigger_usd` | 100 | 40–300 | open profit that moves the stop to breakeven |
| `breakeven_buffer_usd` | 10 | 0–60 | net profit the breakeven stop guarantees, after costs |
| `trail_start_usd` | 100 | 40–400 | open profit that starts the trail (not below the breakeven trigger) |
| `trail_method` | swing | swing, atr, wider, tighter | how the trail follows the move |
| `trail_atr_mult` | 2.0 | 0.5–5.0 | ATR trail distance |
| `swing_lookback_bars` | 3 | 2–12 | bars that define the recent swing low/high |
| `swing_buffer_atr` | 0.2 | 0–1.5 | room beyond the swing point, in ATRs |
| `giveback_from_usd` | 300 | 150–2000 | profit after which the giveback cap applies |
| `max_giveback_pct` | 0.5 | 0.2–0.9 | most of the best profit a big winner may give back |

## Known limits

- A gap through the stop fills at the open, so breakeven is protection, not a guarantee.
- The defaults are starting guesses. Once real Alpaca data is collected, the review compares
  `swing` against `atr`, and the lookback and buffer, one change at a time.
- Course and book material on trailing stops (Brooks, Nison, ArcisFX) should refine these.

## Profit target (test only, added 2026-12-14)

`target_r` (default 0 = no target) closes a trade at the next open after a 5-minute bar ends at least `target_r` x the risk budget in profit. It exists for past-data tests of exit rules. It is human-only: the review cannot propose it, because Nil's design has no profit cap ($100 is a minimum aim).
