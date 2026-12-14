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
from .days import EXIT_SLOT, Day, slot_of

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
def trades(d: Day, rule: str, stop_pct: float, best_case: bool = False) -> list[dict]:
    """All trades of one day: dicts with side, slots, mid entry/exit, how it ended and net bps."""
    sig = RULES[rule][1]
    c = d._tf.get("scalp_ctx")
    if c is None:
        c = d._tf["scalp_ctx"] = Ctx(d, 5)
    cost = costs_for(d.symbol)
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
        end = min(t0 + MAX_BARS, EXIT_SLOT)
        how, t_out, x = "time", end, d.open_at(end)
        for t in range(t0, end):
            if d.h[t] is None:
                continue
            hit_t = (d.h[t] >= tgt + TICK) if side > 0 else (d.l[t] <= tgt - TICK)
            hit_s = (d.l[t] <= stp) if side > 0 else (d.h[t] >= stp)
            if hit_s and (not hit_t or not best_case):
                gap = (d.o[t] < stp) if side > 0 else (d.o[t] > stp)
                how, t_out, x = "stop", t, (d.o[t] if gap and t > t0 else stp)
                break
            if hit_t:
                how, t_out, x = "target", t, tgt
                break
        if x is None:
            break
        # costs in bps of the entry price
        c_bps = cost.half_spread / e * 1e4                                    # entry at market
        if how != "target":
            c_bps += cost.half_spread / x * 1e4                               # market or stop exit
        if how == "stop":
            c_bps += cost.stop_slippage_bps
        qty = POSITION / e
        sell_px = x if side > 0 else e
        c_bps += (sell_px * qty * SEC_FEE_PER_DOLLAR_SOLD + min(qty * FINRA_TAF_PER_SHARE, 8.30)) / POSITION * 1e4
        gross = side * (x - e) / e * 1e4
        net = gross - c_bps
        out.append({"side": side, "in": t0, "out": t_out, "entry": e, "exit": x, "how": how,
                    "gross": gross, "net": net, "cost": c_bps})
        day_bps += net
        busy = t_out + 1 if how != "time" else t_out
    return out


def hypothesis_fn(rule: str, stop_pct: float):
    """For the stage-1 scan (cautious reading). Exit prices carry the stop slippage; the scan
    takes the spread off itself."""
    def f(d: Day):
        ts = trades(d, rule, stop_pct)
        res = []
        for x in ts:
            px = x["exit"]
            if x["how"] == "stop":
                px -= x["side"] * x["entry"] * costs_for(d.symbol).stop_slippage_bps / 1e4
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
            for s in STOPS:
                r = {"symbol": sym, "rule": rule, "stop": s, "days": nd}
                for mode, best in (("cautious", False), ("best", True)):
                    ts = [t for d in good_days for t in trades(d, rule, s, best)]
                    n = len(ts)
                    wins = sum(1 for t in ts if t["net"] > 0)
                    avg_cost = sum(t["cost"] for t in ts) / n if n else 0.0
                    net = sum(t["net"] for t in ts)
                    r[mode] = {"n": n, "win": wins / n if n else None, "net_bps": net / n if n else None,
                               "per_day_usd": net / 1e4 * POSITION / nd if nd else None,
                               "targets": sum(t["how"] == "target" for t in ts) / n if n else None,
                               "avg_cost_bps": avg_cost}
                ca = r["cautious"]
                # win rate needed to break even if wins make the target and losses take the stop
                tb, sb = TARGET * 1e4, s * 1e4
                c = ca["avg_cost_bps"]
                r["needed"] = (sb + c) / (tb + sb) if tb + sb else None
                r["trades_per_day"] = ca["n"] / nd if nd else 0
                rows.append(r)
    return rows


def report(rows: list[dict], stamp: str) -> str:
    def pct(x):
        return "-" if x is None else f"{100 * x:.0f}%"

    def usd(x):
        return "-" if x is None else f"${x:,.0f}"
    L = [f"# Scalping 0.1% moves: what our data says ({stamp})", "",
         "Design years 2016-2024 only. Profit target 0.1% (about $100 on a $100k position), stops 0.05%, "
         "0.1% or 0.2%, one trade at a time, at most an hour each, flat by 15:55, stop for the day after a "
         "1% loss. Costs: spread, stop slippage, SEC and FINRA fees. A target needs a trade 1 cent through it.",
         "",
         "Our bars are 5 minutes, so when one bar touches both the target and the stop we can't tell which "
         "came first. 'Cautious' counts the stop (this is the counted test); 'best case' counts the target. "
         "The truth is in between.", "",
         "Win rate needed = the rate at which full targets and full stops break even after the average cost. "
         "$ a day and a month (21 trading days) are for a $100k position.", "",
         "| ETF | Rule | Stop | Trades a day | Win needed | Win cautious | Win best case | Net bps a trade (cautious / best) | $ a day cautious | $ a day best | $ a month best |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        ca, be = r["cautious"], r["best"]
        nb = lambda x: "-" if x is None else f"{x:.1f}"
        L.append(f"| {r['symbol']} | {r['rule']} | {stop_label(r['stop'])} | {r['trades_per_day']:.1f} | "
                 f"{pct(r['needed'])} | {pct(ca['win'])} | {pct(be['win'])} | {nb(ca['net_bps'])} / {nb(be['net_bps'])} | "
                 f"{usd(ca['per_day_usd'])} | {usd(be['per_day_usd'])} | "
                 f"{usd(None if be['per_day_usd'] is None else 21 * be['per_day_usd'])} |")
    best = max((r for r in rows if r["rule"] != "S0" and r["cautious"]["per_day_usd"] is not None),
               key=lambda r: r["cautious"]["per_day_usd"], default=None)
    if best:
        L += ["", f"Best cautious result: {best['symbol']} {best['rule']} with a {stop_label(best['stop'])} stop, "
              f"{usd(best['cautious']['per_day_usd'])} a day ({usd(21 * best['cautious']['per_day_usd'])} a month) "
              f"on {best['trades_per_day']:.1f} trades a day; best case {usd(best['best']['per_day_usd'])} a day."]
    L += ["", "Rules:"] + [f"- {k}: {v[0]}" for k, v in RULES.items()]
    return "\n".join(L) + "\n"
