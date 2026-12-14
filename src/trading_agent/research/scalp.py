"""Scalping track (Nil, Dec 14: "capture micro moves of 0.1% multiple times a day").

Each rule enters at the open of the 5-minute bar after its signal, takes profit with a limit order
0.1% away, and has a stop 0.05%, 0.1% or 0.2% away. One trade at a time, entries 09:35-15:30, a trade
lasts at most one hour, flat by 15:55, and the day stops after a 1% loss on a $100k position (our
daily guardrail). Costs: half the spread on every market fill (entry, stop, time exit), the ETF's
stop slippage on stop exits, the SEC and FINRA fees on the sale; a profit-target limit fills only if
price trades 1 cent through it and pays no spread.

The weak point is our data: 5-minute bars. When a bar touches both the target and the stop we cannot
tell which came first, so every figure is given twice: "cautious" (stop first, the counted test) and
"best case" (target first). The truth is in between; the gap is the price of not having 1-minute or
tick data.

Al Brooks (scalping-during-the-open.md): a scalp whose target is about the size of its risk needs a
win rate around 70-80% after costs, and most traders can't get it; he prefers swing trades.
Design years only (2016-2024); the vault is not read.
"""

from __future__ import annotations

import hashlib

from ..universe import FINRA_TAF_PER_SHARE, SEC_FEE_PER_DOLLAR_SOLD, costs_for
from .brooks import TICK, Ctx, _good
from .days import EXIT_SLOT, SLOTS, Day, slot_of

TARGET = 0.001                     # 0.1%
STOPS = (0.0005, 0.001, 0.002)     # 0.05%, 0.1%, 0.2%
LAST_ENTRY = slot_of("15:30")
MAX_BARS = 12                      # one hour
POSITION = 100_000.0               # dollars, Nil's example
DAY_LOSS_BPS = -100.0              # 1% of a $100k account on a $100k position
SYMBOLS = ("SPY", "QQQ", "IWM")


# -- entry signals: (bar index in ctx) -> side or 0, using only closed bars -------------------------------
def _rand(c: Ctx, i: int) -> int:
    """Baseline: a coin toss on every bar (fixed seed per day and bar)."""
    h = hashlib.sha256(f"{c.d.symbol}{c.d.day}{i}".encode()).digest()[0]
    return 1 if h & 1 else -1


def _trend_bar(c: Ctx, i: int) -> int:
    """A good trend bar on the side of a rising (falling) EMA20: go its way."""
    g = c.good[i]
    if g > 0 and c.b[i].close > c.ema[i] > c.ema[i - 5]:
        return 1
    if g < 0 and c.b[i].close < c.ema[i] < c.ema[i - 5]:
        return -1
    return 0


def _ema_pullback(c: Ctx, i: int) -> int:
    """Pullback to a rising EMA20 and a bull bar closing above the prior bar's high (mirror)."""
    b, p = c.b[i], c.b[i - 1]
    up, dn = c.ema[i] > c.ema[i - 10], c.ema[i] < c.ema[i - 10]
    if up and min(b.low, p.low) <= c.ema[i] and b.close > p.high and b.close > b.open:
        return 1
    if dn and max(b.high, p.high) >= c.ema[i] and b.close < p.low and b.close < b.open:
        return -1
    return 0


def _vwap_fade(c: Ctx, i: int) -> int:
    """Close stretched more than 2 average bar ranges from VWAP: fade it."""
    slot = c.b[i].start
    vw = c.d.vwap_upto(slot)
    if vw is None or not c.r20[i]:
        return 0
    x = c.b[i].close - vw
    return -1 if x > 2 * c.r20[i] else 1 if x < -2 * c.r20[i] else 0


def _momentum(sign: int):
    def f(c: Ctx, i: int) -> int:
        b = c.b[i]
        r = (b.close - b.open) / b.open
        return sign * (1 if r > TARGET else -1 if r < -TARGET else 0)
    return f


def _or_break(c: Ctx, i: int) -> int:
    """Close beyond the first 30 minutes' range: its way (each side once a day)."""
    slot = c.b[i].start
    if slot < 6:
        return 0
    rng = c.d.range_upto(5)
    if not rng:
        return 0
    hi, lo = rng
    b, p = c.b[i], c.b[i - 1]
    if b.close > hi >= p.close:
        return 1
    if b.close < lo <= p.close:
        return -1
    return 0


RULES = {
    "S0": ("coin toss on every bar (the baseline)", _rand),
    "S1": ("good trend bar with the EMA20 trend, go its way", _trend_bar),
    "S2": ("pullback to the EMA20, then a bar closing beyond the prior bar, with the trend", _ema_pullback),
    "S3": ("stretched 2 bar-ranges from VWAP, fade it", _vwap_fade),
    "S4": ("a 5-minute bar moved more than 0.1%, follow it", _momentum(1)),
    "S5": ("a 5-minute bar moved more than 0.1%, fade it", _momentum(-1)),
    "S6": ("close beyond the first 30 minutes' range, its way", _or_break),
}


# -- the simulation ---------------------------------------------------------------------------------------
EXITS = {
    "fixed": "take the whole position off at +0.1%; at most an hour",
    "trail": "no target: a trailing stop the stop's distance behind the best price, flat by 15:55",
    "half": "half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55",
}
SUFFIX = {"fixed": "", "trail": "t", "half": "h"}


def _leg_exit(d: Day, side: int, e: float, t0: int, end: int, stop: float, trail: float | None,
              target: float | None, best_case: bool, floor: float | None = None):
    """Run one leg from slot t0: (slot, price, how). The stop is checked before the target unless
    best_case; a trailing stop moves only after a bar closes (it never uses that bar's own high)."""
    best = e
    for t in range(t0, end):
        if d.h[t] is None:
            continue
        hit_t = target is not None and ((d.h[t] >= target + TICK) if side > 0 else (d.l[t] <= target - TICK))
        hit_s = (d.l[t] <= stop) if side > 0 else (d.h[t] >= stop)
        if hit_s and hit_t and not best_case:
            first = _minute_order(d, t, side, stop, target)
            if first == "target":
                return t, target, "target"
        if hit_s and (not hit_t or not best_case):
            gap = (d.o[t] < stop) if side > 0 else (d.o[t] > stop)
            return t, (d.o[t] if gap and t > t0 else stop), "stop"
        if hit_t:
            return t, target, "target"
        if trail is not None:
            best = max(best, d.h[t]) if side > 0 else min(best, d.l[t])
            new = best * (1 - side * trail)
            if floor is not None:
                new = max(new, floor) if side > 0 else min(new, floor)
            stop = max(stop, new) if side > 0 else min(stop, new)
    return end, d.open_at(end), "time"


def _minute_order(d: Day, t: int, side: int, stop: float, target: float) -> str | None:
    """Which of stop and target the 1-minute bars inside 5-minute slot t touched first. A minute
    that touches both counts as the stop (cautious). None when there are no 1-minute bars."""
    mins = d._tf.get("m1", {}).get(t)
    if not mins:
        return None
    d._tf["m1_used"] = d._tf.get("m1_used", 0) + 1
    for _, h, l, _c in mins:
        if (l <= stop) if side > 0 else (h >= stop):
            return "stop"
        if (h >= target + TICK) if side > 0 else (l <= target - TICK):
            return "target"
    return "stop"  # the 5-minute bar touched both; minute data disagree, stay cautious


def attach_minutes(by_sym: dict[str, list[Day]], minute_bars) -> int:
    """Put each session's 1-minute bars on its Day, grouped by 5-minute slot. Returns slots filled."""
    from ..clock import session_day, to_et
    index = {(sym, d.day): d for sym, days in by_sym.items() for d in days}
    n = 0
    for b in minute_bars:
        d = index.get((b.symbol, session_day(b.ts)))
        if d is None:
            continue
        t = to_et(b.ts)
        m = t.hour * 60 + t.minute - 570
        if not 0 <= m < SLOTS * 5:
            continue
        slot = d._tf.setdefault("m1", {}).setdefault(m // 5, [])
        if not slot:
            n += 1
        slot.append((b.open, b.high, b.low, b.close))
    return n


def minute_coverage(by_sym: dict[str, list[Day]]) -> float:
    days = [d for ds in by_sym.values() for d in ds]
    return sum(1 for d in days if d._tf.get("m1")) / len(days) if days else 0.0


def _costs(d: Day, side: int, e: float, legs) -> float:
    """bps of the entry price: spread on entry and on each market/stop exit, stop slippage, sale fees.
    legs: (share of the position, exit price, how)."""
    cost = costs_for(d.symbol)
    c = cost.half_spread / e * 1e4
    for w, x, how in legs:
        if how != "target":
            c += w * cost.half_spread / x * 1e4
        if how == "stop":
            c += w * cost.stop_slippage_bps
        qty = w * POSITION / e
        sell_px = x if side > 0 else e
        c += (sell_px * qty * SEC_FEE_PER_DOLLAR_SOLD + min(qty * FINRA_TAF_PER_SHARE, 8.30)) / POSITION * 1e4
    return c


def trades(d: Day, rule: str, stop_pct: float, best_case: bool = False, exit: str = "fixed") -> list[dict]:
    """All trades of one day: dicts with side, slots, mid entry, blended exit, how it ended and net bps."""
    sig = RULES[rule][1]
    c = d._tf.get("scalp_ctx")
    if c is None:
        c = d._tf["scalp_ctx"] = Ctx(d, 5)
    out, busy, day_bps = [], -1, 0.0
    for i in range(max(c.t0, 20), len(c.b) - 1):
        if day_bps <= DAY_LOSS_BPS:
            break
        t0 = c.b[i + 1].start
        if t0 < busy or t0 > LAST_ENTRY:
            continue
        side = sig(c, i)
        if rule == "S6" and side and any(x["side"] == side for x in out):
            side = 0
        if not side or d.o[t0] is None:
            continue
        e = d.o[t0]
        tgt, stp = e * (1 + side * TARGET), e * (1 - side * stop_pct)
        if exit == "fixed":
            t1, x1, how = _leg_exit(d, side, e, t0, min(t0 + MAX_BARS, EXIT_SLOT), stp, None, tgt, best_case)
            legs = [(1.0, x1, how)]
            t_out = t1
        elif exit == "trail":
            t1, x1, how = _leg_exit(d, side, e, t0, EXIT_SLOT, stp, stop_pct, None, best_case)
            legs = [(1.0, x1, how)]
            t_out = t1
        else:  # half
            t1, x1, how = _leg_exit(d, side, e, t0, EXIT_SLOT, stp, None, tgt, best_case)
            if how != "target":
                legs, t_out = [(1.0, x1, how)], t1
            else:
                t2, x2, how2 = _leg_exit(d, side, e, t1 + 1, EXIT_SLOT, e, stop_pct, None, best_case, floor=e) \
                    if t1 + 1 < EXIT_SLOT else (EXIT_SLOT, d.open_at(EXIT_SLOT), "time")
                legs, t_out, how = [(0.5, x1, "target"), (0.5, x2, how2)], t2, "target+" + how2
        if any(x is None for _, x, _ in legs):
            break
        x = sum(w * px for w, px, _ in legs)
        c_bps = _costs(d, side, e, legs)
        gross = side * (x - e) / e * 1e4
        net = gross - c_bps
        out.append({"side": side, "in": t0, "out": t_out, "entry": e, "exit": x, "how": how,
                    "gross": gross, "net": net, "cost": c_bps,
                    "slip_exit": sum(w * px for w, px, h in legs if h == "stop")})
        day_bps += net
        busy = t_out + 1 if how != "time" else t_out
    return out


def hypothesis_fn(rule: str, stop_pct: float, exit: str = "fixed"):
    """For the stage-1 scan (cautious reading). Exit prices carry the stop slippage; the scan
    takes the spread off itself."""
    def f(d: Day):
        res = []
        for x in trades(d, rule, stop_pct, exit=exit):
            # the scan takes the full spread off (both sides); put the rest of our costs in the exit price
            rest = x["cost"] - 2 * costs_for(d.symbol).half_spread / x["entry"] * 1e4
            px = x["exit"] - x["side"] * x["entry"] * rest / 1e4
            res.append((x["side"], x["in"], x["out"], x["entry"], px))
        return res or None
    return f


def stop_label(s: float) -> str:
    return f"{s * 100:.2f}".rstrip("0").rstrip(".") + "%"


# -- the facts report --------------------------------------------------------------------------------------
def measure(by_sym: dict[str, list[Day]]) -> list[dict]:
    rows = []
    for sym, days in sorted(by_sym.items()):
        good_days = [d for d in days if d.complete()]
        nd = len(good_days)
        for rule in RULES:
          for ex in EXITS:
            for s in STOPS:
                r = {"symbol": sym, "rule": rule, "stop": s, "exit": ex, "days": nd}
                for mode, best in (("cautious", False), ("best", True)):
                    ts = [t for d in good_days for t in trades(d, rule, s, best, ex)]
                    n = len(ts)
                    wins = sum(1 for t in ts if t["net"] > 0)
                    avg_cost = sum(t["cost"] for t in ts) / n if n else 0.0
                    net = sum(t["net"] for t in ts)
                    r[mode] = {"n": n, "win": wins / n if n else None, "net_bps": net / n if n else None,
                               "per_day_usd": net / 1e4 * POSITION / nd if nd else None,
                               "targets": sum(t["how"].startswith("target") for t in ts) / n if n else None,
                               "avg_win_bps": (sum(t["net"] for t in ts if t["net"] > 0) / wins) if wins else None,
                               "avg_cost_bps": avg_cost}
                ca = r["cautious"]
                # win rate needed to break even if wins make the target and losses take the stop
                tb, sb = TARGET * 1e4, s * 1e4
                c = ca["avg_cost_bps"]
                r["needed"] = (sb + c) / (tb + sb) if ex == "fixed" else None
                r["trades_per_day"] = ca["n"] / nd if nd else 0
                rows.append(r)
    return rows


def report(rows: list[dict], stamp: str, minutes: float = 0.0) -> str:
    def pct(x):
        return "-" if x is None else f"{100 * x:.0f}%"

    def usd(x):
        return "-" if x is None else f"${x:,.0f}"

    def nb(x):
        return "-" if x is None else f"{x:.1f}"
    L = [f"# Scalping 0.1% moves: what our data says ({stamp})", "",
         "Design years 2016-2024 only, SPY, QQQ and IWM. Entries on 5-minute bars, one trade at a time, entries "
         "09:35-15:30, flat by 15:55, stop for the day after a 1% loss. Stops 0.05%, 0.1% or 0.2%. Costs: "
         "spread, stop slippage, SEC and FINRA fees; a target needs a trade 1 cent through it. "
         "$ figures are for a $100k position; a month is 21 trading days.", "",
         "Three exits (Nil, Dec 14: let winners run past $100 if that makes more with fewer trades):"]
    L += [f"- {k}: {v}" for k, v in EXITS.items()]
    if minutes:
        L += ["",
              f"Entries are on 5-minute bars. When one 5-minute bar touches both the stop and the target, its five "
              f"1-minute bars say which came first (1-minute bars cover {100 * minutes:.0f}% of these days; a minute "
              f"that touches both counts as the stop). 'Cautious' is that reading and is the counted test; 'best "
              f"case' always counts the target.", ""]
    else:
        L += ["",
              "Our bars are 5 minutes, so when one bar touches both the stop and the target we can't tell which "
              "came first. 'Cautious' counts the stop (this is the counted test); 'best case' counts the target. "
              "The truth is in between.", ""]
    L += [
          "## Best rule for each exit (cautious), against the coin toss", "",
          "| Exit | Best rule | ETF | Stop | Trades a day | Win | $ a day cautious | $ a day best case | $ a month cautious | Coin toss $ a day |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for ex in EXITS:
        rs_ = [r for r in rows if r["exit"] == ex and r["rule"] != "S0" and r["cautious"]["per_day_usd"] is not None]
        if not rs_:
            continue
        b = max(rs_, key=lambda r: r["cautious"]["per_day_usd"])
        coin = [r for r in rows if r["exit"] == ex and r["rule"] == "S0" and r["symbol"] == b["symbol"]
                and r["stop"] == b["stop"]]
        L.append(f"| {ex} | {b['rule']} | {b['symbol']} | {stop_label(b['stop'])} | {b['trades_per_day']:.1f} | "
                 f"{pct(b['cautious']['win'])} | {usd(b['cautious']['per_day_usd'])} | {usd(b['best']['per_day_usd'])} | "
                 f"{usd(21 * b['cautious']['per_day_usd'])} | {usd(coin[0]['cautious']['per_day_usd'] if coin else None)} |")
    L += ["", "## Every rule", "",
          "Win needed applies to the fixed exit only (full target against full stop).", "",
          "| ETF | Rule | Exit | Stop | Trades a day | Win needed | Win cautious | Win best | Avg win bps | Net bps a trade (cautious / best) | $ a day cautious | $ a day best |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        ca, be = r["cautious"], r["best"]
        L.append(f"| {r['symbol']} | {r['rule']} | {r['exit']} | {stop_label(r['stop'])} | {r['trades_per_day']:.1f} | "
                 f"{pct(r['needed'])} | {pct(ca['win'])} | {pct(be['win'])} | {nb(ca['avg_win_bps'])} | "
                 f"{nb(ca['net_bps'])} / {nb(be['net_bps'])} | {usd(ca['per_day_usd'])} | {usd(be['per_day_usd'])} |")
    L += ["", "Rules:"] + [f"- {k}: {v[0]}" for k, v in RULES.items()]
    return "\n".join(L) + "\n"
