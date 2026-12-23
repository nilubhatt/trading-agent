"""Overnight hold beside the QQQ pair: how much to hold (plan: knowledge-base/strategies/overnight_sizing).

The rule is fresh list 1's "ON", unchanged. This is a choice of how much market to own overnight, not a strategy that
passed: it failed the random-entry check. Design years only. Run with ``research cand --rules overnight_sizing``.
"""

from __future__ import annotations

import json
import statistics

from ..clock import session_day
from ..review.ladder import deflated_sharpe
from ..universe import costs_for, sell_fees
from . import fresh_list1_test as fl
from . import swing_trend_test as sw
from . import trend_test as tt  # noqa: F401  (the cand handler reads tt.TRIALS_FILE as a fallback)
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "overnight-sizing"
TRIALS_FILE = tc.NEW_FILE
TITLE = "Overnight hold beside the QQQ pair: how much to hold"
SIZES = [5_000.0, 10_000.0, 15_000.0, 25_000.0, 33_000.0]
SYMS = fl.IDEAS["ON"]["syms"]
EQUITY = 100_000.0
CRASH_1987 = -0.20
ROOM_NIGHT = 0.005 * EQUITY      # worst night in the data must stay under this
ROOM_CRASH = 0.05 * EQUITY       # a 1987-size night must stay under this


def on_trades(ser, notional: float, every: bool = False, at_close: bool = False) -> list[dict]:
    out = []
    for sym in SYMS:
        rows = ser.get(sym, [])
        for i in range(1, len(rows) - 3):
            r = rows[i]
            if not r.get("ok") or (not every and sw.trend(r) != 1):
                continue
            if at_close:
                t = _close_entry(sym, rows, i, notional)
            else:
                t = fl.trade("ON", sym, rows, i, 1, i + 1, notional)
            if t:
                out.append(t)
    return out


def _close_entry(sym, rows, i, notional) -> dict | None:
    """Same night, bought at the 4:00 close (a market-on-close fill) instead of the 15:55 bar's open."""
    c = costs_for(sym)
    pin, pout = rows[i]["c"] + c.half_spread, rows[i + 1]["o"] - c.half_spread
    qty = int(notional // pin)
    if qty <= 0:
        return None
    net = (pout - pin) * qty - sell_fees(pout, qty)
    return {"sym": sym, "day": rows[i]["day"], "exit_day": rows[i + 1]["day"], "net": round(net, 2),
            "daily": {rows[i + 1]["day"]: net}}


def nights(trades) -> dict:
    """Exit morning -> the night's result, all funds together."""
    out: dict = {}
    for t in trades:
        out[t["exit_day"]] = out.get(t["exit_day"], 0.0) + t["net"]
    return out


def pair_daily(qbars, base, days) -> dict:
    from . import qqq_pair_replay_test as rp
    d = dict.fromkeys(days, 0.0)
    for t in rp.live_trades(qbars, base):
        if t["day"] in d:
            d[t["day"]] += t["net"]
    return d


def series_stats(dl: list[float], days: list[str], years: list[str]) -> dict:
    by_year = {y: round(sum(v for k, v in zip(days, dl) if k[:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    active = [v for v in dl if v != 0]
    sd = statistics.pstdev(dl) if dl else 0.0
    net = round(sum(dl), 2)
    eq = peak = EQUITY
    hit10 = None
    for k, v in zip(days, dl):
        eq += v
        peak = max(peak, eq)
        if hit10 is None and eq <= peak * 0.9:
            hit10 = k
    return {"net": net, "per_year": round(net / len(years), 2), "by_year": by_year, "years_up": f"{up}/{len(years)}",
            "green_days": round(sum(1 for v in active if v > 0) / len(active), 3) if active else 0.0,
            "worst_drop": sw.drop(dl), "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0,
            "hit_10pct": hit10, "days_over_1pct": sum(1 for v in dl if v < -0.01 * EQUITY)}


def worst_gaps(ser) -> dict:
    """Largest one-night fall of each fund, on every night (trend check or not), and Mar 16 2020."""
    out = {}
    for sym in SYMS:
        rows = ser.get(sym, [])
        gaps = [(rows[i]["o"] / rows[i - 1]["c"] - 1, rows[i]["day"]) for i in range(1, len(rows))]
        w = min(gaps) if gaps else (0.0, "")
        m20 = next((g for g, d in gaps if d == "2020-03-16"), None)
        out[sym] = {"worst": round(w[0], 4), "worst_day": w[1], "mar16_2020": None if m20 is None else round(m20, 4)}
    return out


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    years = sorted({d[:4] for d in days})
    pd = pair_daily([b for b in bars if b.symbol == "QQQ"], base, days)
    pair_dl = [pd[k] for k in days]
    gaps = worst_gaps(ser)
    spy = ser["SPY"]
    shares = EQUITY / spy[0]["c"]
    spy_dl = dict.fromkeys(days, 0.0)
    for i in range(1, len(spy)):
        spy_dl[spy[i]["day"]] = (spy[i]["c"] - spy[i - 1]["c"]) * shares
    spy_list = [spy_dl[k] for k in days]
    n_new = tc.n_new(files) + 6
    n_old = tc.n_old(files) + 6
    out = {"years": years, "n_new": n_new, "n_old": n_old, "gaps": gaps,
           "pair": series_stats(pair_dl, days, years), "spy": series_stats(spy_list, days, years), "sizes": {}}
    for size in SIZES:
        tr = on_trades(ser, size)
        on_dl = fl.daily_list(tr, days)
        n = nights(tr)
        mix = [a + b for a, b in zip(on_dl, pair_dl)]
        worst10 = sorted(n.items(), key=lambda kv: kv[1])[:10]
        mar20 = sum(size * (g["mar16_2020"] or 0.0) for g in gaps.values())
        worst_any = sum(size * g["worst"] for g in gaps.values())
        crash = 3 * size * CRASH_1987
        mix_s = series_stats(mix, days, years)
        r = [x / EQUITY for x in mix]
        on_s = series_stats(on_dl, days, years)
        room = (worst10[0][1] if worst10 else 0.0) > -ROOM_NIGHT and crash > -ROOM_CRASH
        out["sizes"][str(int(size))] = {
            "on": on_s, "mix": mix_s, "trades": len(tr), "nights": len(n),
            "nights_over_1pct": sum(1 for v in n.values() if v < -0.01 * EQUITY),
            "worst_nights": [(d, round(v, 2)) for d, v in worst10],
            "stress": {"worst_each_fund": round(worst_any, 2), "mar16_2020": round(mar20, 2), "crash_1987": round(crash, 2)},
            "room": room, "dsr_mix_fresh": round(deflated_sharpe(r, n_new), 3),
            "spy_at_same_drop": round(out["spy"]["net"] * (mix_s["worst_drop"] / out["spy"]["worst_drop"]), 2)
            if out["spy"]["worst_drop"] else None}
    every = on_trades(ser, 15_000.0, every=True)
    close = on_trades(ser, 15_000.0, at_close=True)
    out["every_night"] = {**series_stats(fl.daily_list(every, days), days, years), "trades": len(every),
                          "nights_over_1pct": sum(1 for v in nights(every).values() if v < -0.01 * EQUITY)}
    out["close_fill"] = {"net_at_close": round(sum(t["net"] for t in close), 2),
                         "net_at_1555": out["sizes"]["15000"]["on"]["net"], "trades": len(close)}
    roomy = [s for s, v in out["sizes"].items() if v["room"]]
    pick = roomy[-1] if roomy else None
    out["pick"] = pick
    out["worth_it"] = bool(pick) and out["sizes"][pick]["mix"]["sharpe"] > out["pair"]["sharpe"]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    lines = [{"key": "FL2|ON_EVERY", "run": stamp, "stage": "overnight-sizing", "net_usd": r["every_night"]["net"],
              "passed": False}]
    for s, v in r["sizes"].items():
        lines.append({"key": f"FL2|PAIR+ON_{int(s) // 1000}k", "run": stamp, "stage": "overnight-sizing",
                      "net_usd": v["mix"]["net"], "passed": False})
    return "".join(json.dumps(x, sort_keys=True) + "\n" for x in lines)


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    p = r["pair"]
    L = [f"# {TITLE} ({stamp})", "",
         "Plan written first: knowledge-base/strategies/overnight_sizing/README.md. Design years 2016-2024 only. "
         "**This is a choice of how much market to own overnight, not a strategy that passed** (it failed the "
         "random-entry check in fresh list 1). $100,000 account.", "",
         f"Fresh count after this run: {r['n_new']} (old count on record: {r['n_old']}).", "",
         f"Pick by the rule fixed before the run: **{('$' + format(int(r['pick']), ',') + ' a fund') if r['pick'] else 'none'}**; "
         f"worth it (mix Sharpe above the pair alone): {'yes' if r['worth_it'] else 'no'}.", "",
         "## Overnight hold alone", "",
         "| Size a fund | $ a year | Years up | Green days | Worst drop | Sharpe | Nights over 1% | Worst night | Mar-2020-size night | 1987-size night | Room to spare |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, v in r["sizes"].items():
        o, st = v["on"], v["stress"]
        wn = v["worst_nights"][0] if v["worst_nights"] else ("-", 0)
        L.append(f"| {u(int(s))} | {u(o['per_year'])} | {o['years_up']} | {o['green_days']:.0%} | {u(o['worst_drop'])} | "
                 f"{o['sharpe']:.2f} | {v['nights_over_1pct']} | {u(wn[1])} ({wn[0]}) | {u(st['mar16_2020'])} | "
                 f"{u(st['crash_1987'])} | {'yes' if v['room'] else 'no'} |")
    L += ["", "## Together with the QQQ pair as it trades live", "",
          f"Pair alone: {u(p['per_year'])} a year, {p['years_up']} years up, worst drop {u(p['worst_drop'])}, Sharpe {p['sharpe']:.2f}.", "",
          f"SPY bought and held with $100,000: {u(r['spy']['net'])} ({u(r['spy']['per_year'])} a year), worst drop "
          f"{u(r['spy']['worst_drop'])}, Sharpe {r['spy']['sharpe']:.2f}, 10% stop first hit {r['spy']['hit_10pct']}.", "",
          "| Size a fund | $ a year | Years up | Green days | Worst drop | Sharpe | Days over 1% | 10% stop hit | SPY held, scaled to the same worst drop | Deflated Sharpe (fresh) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for s, v in r["sizes"].items():
        m = v["mix"]
        L.append(f"| {u(int(s))} | {u(m['per_year'])} | {m['years_up']} | {m['green_days']:.0%} | {u(m['worst_drop'])} | "
                 f"{m['sharpe']:.2f} | {m['days_over_1pct']} | {m['hit_10pct'] or 'never'} | "
                 f"{u(v['spy_at_same_drop'] / len(r['years'])) if v['spy_at_same_drop'] is not None else '-'} a year | {v['dsr_mix_fresh']:.2f} |")
    e = r["every_night"]
    L += ["", "## Every night instead of the trend check ($15,000 a fund, information only)", "",
          f"{u(e['per_year'])} a year, {e['years_up']} years up, worst drop {u(e['worst_drop'])}, Sharpe {e['sharpe']:.2f}, "
          f"nights over 1%: {e['nights_over_1pct']}, 10% stop hit: {e['hit_10pct'] or 'never'}. With the trend check: "
          f"{u(r['sizes']['15000']['on']['per_year'])} a year, worst drop {u(r['sizes']['15000']['on']['worst_drop'])}.", "",
          "## Fills ($15,000 a fund)", "",
          f"Bought at the 15:55 bar's open: {u(r['close_fill']['net_at_1555'])}. Bought at the 4:00 close (a market-on-close "
          f"order): {u(r['close_fill']['net_at_close'])}.", "",
          "## Largest one-night falls in the data (every night, trend check or not)", ""]
    for sym, g in r["gaps"].items():
        L.append(f"- {sym}: {g['worst']:.1%} on {g['worst_day']}; Mar 16 2020: "
                 f"{'-' if g['mar16_2020'] is None else format(g['mar16_2020'], '.1%')}")
    L += ["", "## Ten worst nights at $15,000 a fund", ""]
    for d, v in r["sizes"]["15000"]["worst_nights"]:
        L.append(f"- {d}: {u(v)}")
    return "\n".join(L) + "\n"
