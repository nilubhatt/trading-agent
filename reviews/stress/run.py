"""Independent stress test of the climax-range fade rule (lead Q60f_5).

Built only from review/spec.md and review/DATA-FORMAT.md.
Run:  python -I run.py --data <dir> --out <dir>
Standard library only. Reads 5-minute files for 2016-2024 only (never 2025+).
"""
import argparse
import csv
import json
import math
import os
import random
import statistics
import sys
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
YEARS = list(range(2016, 2025))          # design years only; locked years are never opened
EPS = 1e-9                               # tolerance for price comparisons (cent arithmetic in floats)
TICK = 0.01

BASE_ETFS = {"SPY": 0.005, "QQQ": 0.005, "IWM": 0.005, "GLD": 0.02, "UNG": 0.005}
EXTRA_ETFS = {"XLK": 0.015, "XLF": 0.005, "XLE": 0.010}

BASE_PARAMS = dict(mult=2.0, near=0.25, wlo=2, whi=24, avg_n=20, delay=1)
SHUFFLES = 1000
SEED = 20261216

LAST_SIGNAL_SLOT = 66   # 14:55
LAST_MANAGE_SLOT = 76   # 15:50
CLOSE_SLOT = 77         # 15:55


# ----------------------------------------------------------------------------- data
class Series:
    """All regular-hours bars of one ETF, in time order, across 2016-2024."""

    def __init__(self):
        self.o, self.h, self.l, self.c, self.slot = [], [], [], [], []
        self.days = []          # (date, start_idx, end_idx_exclusive, n_bars)
        self.rng = []
        self._avg = {}
        self.info = {"rows_read": 0, "rows_outside_rth": 0, "naive_timestamps": 0,
                     "duplicates": 0, "days_total": 0, "days_used": 0, "years_loaded": []}

    def avg(self, n):
        """avg[i] = mean range of the n bars ending with bar i (fewer at series start)."""
        if n not in self._avg:
            out = [0.0] * len(self.rng)
            s = 0.0
            for i, r in enumerate(self.rng):
                s += r
                if i >= n:
                    s -= self.rng[i - n]
                out[i] = s / min(i + 1, n)
            self._avg[n] = out
        return self._avg[n]


def load_series(data_dir, etf):
    folder = os.path.join(data_dir, "5min", etf)
    rows = {}
    s = Series()
    for y in YEARS:
        path = os.path.join(folder, f"{y}.csv")
        if not os.path.isfile(path):
            continue
        s.info["years_loaded"].append(y)
        with open(path, newline="") as f:
            rd = csv.reader(f)
            header = [x.strip().lower() for x in next(rd)]
            ix = {k: header.index(k) for k in ("ts", "open", "high", "low", "close")}
            for row in rd:
                if not row:
                    continue
                s.info["rows_read"] += 1
                dt = datetime.fromisoformat(row[ix["ts"]].strip())
                if dt.tzinfo is None:
                    s.info["naive_timestamps"] += 1
                    dt = dt.replace(tzinfo=timezone.utc)
                dt = dt.astimezone(NY)
                if not (2016 <= dt.year <= 2024):
                    continue
                mins = dt.hour * 60 + dt.minute - 570
                if dt.second or mins < 0 or mins % 5 or mins // 5 > CLOSE_SLOT:
                    s.info["rows_outside_rth"] += 1
                    continue
                key = (dt.date(), mins // 5)
                if key in rows:
                    s.info["duplicates"] += 1
                rows[key] = (float(row[ix["open"]]), float(row[ix["high"]]),
                             float(row[ix["low"]]), float(row[ix["close"]]))
    cur_day, start = None, 0
    for (d, slot) in sorted(rows):
        o, h, l, c = rows[(d, slot)]
        if d != cur_day:
            if cur_day is not None:
                s.days.append((cur_day, start, len(s.o), len(s.o) - start))
            cur_day, start = d, len(s.o)
        s.o.append(o); s.h.append(h); s.l.append(l); s.c.append(c); s.slot.append(slot)
        s.rng.append(h - l)
    if cur_day is not None:
        s.days.append((cur_day, start, len(s.o), len(s.o) - start))
    s.info["days_total"] = len(s.days)
    s.info["days_used"] = sum(1 for d in s.days if d[3] >= 75)
    return s


# ----------------------------------------------------------------------------- rule
def body_sign(o, c):
    return 1 if c > o else (-1 if c < o else 0)


def good_bull(o, h, l, c):
    r = h - l
    return r > 0 and c > o and abs(c - o) >= 0.4 * r and 3 * (c - l) >= 2 * r


def good_bear(o, h, l, c):
    r = h - l
    return r > 0 and c < o and abs(c - o) >= 0.4 * r and 3 * (h - c) >= 2 * r


def find_setups(s, p):
    """Return one setup per day at most: (day_idx, k_signal, side, pair_high, pair_low)."""
    O, H, L, C, SL = s.o, s.h, s.l, s.c, s.slot
    A = s.avg(p["avg_n"])
    min_idx = p["avg_n"] + 1          # 22nd bar of the series when avg_n = 20
    out = []
    for di, (d, start, end, nb) in enumerate(s.days):
        if nb < 75:
            continue

        def usable(i):
            return start <= i < end and SL[i] <= LAST_SIGNAL_SLOT and i + 1 < end

        pair_j = None
        for j in range(start, end):
            if not usable(j):
                break
            if j < min_idx:
                continue
            a = A[j - 2]
            if s.rng[j] >= p["mult"] * a and s.rng[j - 1] >= p["mult"] * a:
                b1, b0 = body_sign(O[j - 1], C[j - 1]), body_sign(O[j], C[j])
                if b1 and b0 and b1 == -b0:
                    pair_j = j
                    break
        if pair_j is None:
            continue
        j = pair_j
        ph = max(H[j], H[j - 1])
        pl = min(L[j], L[j - 1])
        for k in range(j + p["wlo"], j + p["whi"] + 1):
            if not usable(k):
                break
            a = A[k]
            if good_bear(O[k], H[k], L[k], C[k]) and H[k] >= ph - p["near"] * a - EPS:
                out.append((di, k, -1, ph, pl))
                break
            if good_bull(O[k], H[k], L[k], C[k]) and L[k] <= pl + p["near"] * a + EPS:
                out.append((di, k, 1, ph, pl))
                break
    return out


def simulate(s, setups, delay=1):
    """Turn setups into trades. Returns list of dicts with raw fill/exit prices."""
    O, H, L, C, SL = s.o, s.h, s.l, s.c, s.slot
    trades = []
    for di, k, side, ph, pl in setups:
        d, start, end, nb = s.days[di]
        e = k + delay
        if e >= end or SL[e] >= CLOSE_SLOT:
            continue
        mid = (ph + pl) / 2
        if side == 1:
            trig = H[k] + TICK
            if H[e] < trig - EPS:
                continue
            entry = max(trig + TICK, O[e])
            stop = pl - TICK
            if abs(entry - stop) < EPS or mid <= entry + EPS:
                continue
        else:
            trig = L[k] - TICK
            if L[e] > trig + EPS:
                continue
            entry = min(trig - TICK, O[e])
            stop = ph + TICK
            if abs(entry - stop) < EPS or mid >= entry - EPS:
                continue
        past_stop = (side == 1 and entry < stop - EPS) or (side == -1 and entry > stop + EPS)
        exit_px, reason, last, xb = None, None, None, None
        for b in range(e, end):
            if SL[b] > LAST_MANAGE_SLOT:
                break
            last = b
            if side == 1:
                if L[b] <= stop + EPS:
                    exit_px = stop - TICK if b == e else min(stop - TICK, O[b])
                    reason = "stop"; xb = b; break
                if b == e:
                    continue
                if H[b] >= mid + TICK - EPS:
                    exit_px = max(mid, O[b]); reason = "target"; xb = b; break
            else:
                if H[b] >= stop - EPS:
                    exit_px = stop + TICK if b == e else max(stop + TICK, O[b])
                    reason = "stop"; xb = b; break
                if b == e:
                    continue
                if L[b] <= mid - TICK + EPS:
                    exit_px = min(mid, O[b]); reason = "target"; xb = b; break
        if exit_px is None:
            closing = [b for b in range(e, end) if SL[b] == CLOSE_SLOT]
            if closing:
                exit_px, reason = O[closing[0]], "close"
            else:   # 15:55 bar missing: fall back to the close of the last bar held
                exit_px, reason = C[last], "close_fallback"
        # exit priced better than anything the exit bar traded (long above its high, short below its low)
        impossible = xb is not None and ((side == 1 and exit_px > H[xb] + EPS) or
                                         (side == -1 and exit_px < L[xb] - EPS))
        trades.append({"date": d.isoformat(), "year": d.year, "side": side,
                       "entry_past_stop": past_stop, "exit_outside_bar": impossible,
                       "entry": entry, "exit": exit_px, "reason": reason,
                       "stop": stop, "target": mid, "signal_slot": SL[k], "entry_slot": SL[e]})
    return trades


def net_bps(t, hs, cost_mult=1.0, slip=0.0, stop_bps=0.0):
    side = t["side"]
    ent = t["entry"] + side * slip
    ex = t["exit"] - side * slip
    if t["reason"] == "stop" and stop_bps:
        ex = ex * (1 - side * stop_bps / 1e4)
    cost = 2 * hs * cost_mult / t["entry"] * 1e4
    return side * (ex - ent) / ent * 1e4 - cost


# ----------------------------------------------------------------------------- stats
def summarize(trades, nets, years):
    n = len(nets)
    by_year = {y: 0.0 for y in years}
    for t, x in zip(trades, nets):
        by_year[t["year"]] = by_year.get(t["year"], 0.0) + x
    total = sum(nets)
    mean = total / n if n else 0.0
    sd = statistics.stdev(nets) if n > 1 else 0.0
    yrs = sorted(by_year)
    worst = min(yrs, key=lambda y: by_year[y]) if yrs else None
    return {
        "trades": n,
        "net_bps_per_trade": round(mean, 3),
        "total_bps": round(total, 1),
        "t_stat": round(mean / (sd / math.sqrt(n)), 2) if n > 1 and sd > 0 else None,
        "win_rate": round(sum(1 for x in nets if x > 0) / n, 3) if n else None,
        "share_years_positive": round(sum(1 for y in yrs if by_year[y] > 0) / len(yrs), 3) if yrs else None,
        "worst_year": worst,
        "worst_year_bps": round(by_year[worst], 1) if worst is not None else None,
        "by_year_bps": {str(y): round(by_year[y], 1) for y in yrs},
    }


def max_drawdown(seq):
    peak = cum = dd = 0.0
    for x in seq:
        cum += x
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    return dd


def longest_losing(seq):
    best = cur = 0
    for x in seq:
        cur = cur + 1 if x < 0 else 0
        best = max(best, cur)
    return best


def pct(sorted_vals, q):
    if not sorted_vals:
        return None
    i = min(len(sorted_vals) - 1, max(0, math.ceil(q * len(sorted_vals)) - 1))
    return sorted_vals[i]


def order_risk(nets, rnd):
    dds, streaks = [], []
    arr = list(nets)
    for _ in range(SHUFFLES):
        rnd.shuffle(arr)
        dds.append(max_drawdown(arr))
        streaks.append(longest_losing(arr))
    dds.sort(); streaks.sort()
    return {
        "real_order_max_dd_bps": round(max_drawdown(nets), 1),
        "real_order_longest_losing_streak": longest_losing(nets),
        "shuffled_median_max_dd_bps": round(pct(dds, 0.5), 1) if dds else None,
        "shuffled_p95_max_dd_bps": round(pct(dds, 0.95), 1) if dds else None,
        "shuffled_median_longest_losing_streak": pct(streaks, 0.5),
        "shuffled_p95_longest_losing_streak": pct(streaks, 0.95),
        "total_bps": round(sum(nets), 1),
    }


def concentration(trades, nets):
    n = len(nets)
    total = sum(nets)
    if n == 0:
        return {"trades": 0}
    k5 = max(1, math.ceil(0.05 * n))
    order = sorted(range(n), key=lambda i: nets[i], reverse=True)
    top5 = set(order[:k5])
    top5_sum = sum(nets[i] for i in top5)
    by_day = {}
    for t, x in zip(trades, nets):
        by_day[t["date"]] = by_day.get(t["date"], 0.0) + x
    days = sorted(by_day, key=lambda d: by_day[d], reverse=True)[:10]
    top_days_sum = sum(by_day[d] for d in days)
    rest5 = [nets[i] for i in range(n) if i not in top5]
    rest_days = [x for t, x in zip(trades, nets) if t["date"] not in set(days)]

    def share(part):
        return round(part / total, 3) if total > 0 else None

    return {
        "trades": n, "total_bps": round(total, 1),
        "best_5pct_count": k5, "best_5pct_sum_bps": round(top5_sum, 1),
        "best_5pct_share_of_total": share(top5_sum),
        "without_best_5pct_total_bps": round(sum(rest5), 1),
        "without_best_5pct_bps_per_trade": round(sum(rest5) / len(rest5), 3) if rest5 else None,
        "best_10_days_sum_bps": round(top_days_sum, 1),
        "best_10_days_share_of_total": share(top_days_sum),
        "without_best_10_days_total_bps": round(sum(rest_days), 1),
        "without_best_10_days_bps_per_trade": round(sum(rest_days) / len(rest_days), 3) if rest_days else None,
    }


# ----------------------------------------------------------------------------- cases
NEIGHBOURS = [
    ("pair_1.75x", {"mult": 1.75}), ("pair_2.25x", {"mult": 2.25}),
    ("near_0.15", {"near": 0.15}), ("near_0.35", {"near": 0.35}),
    ("window_2-18", {"whi": 18}), ("window_2-30", {"whi": 30}),
    ("avg_14", {"avg_n": 14}), ("avg_30", {"avg_n": 30}),
]
PNL_CASES = [
    ("costs_x2", dict(cost_mult=2.0)), ("costs_x3", dict(cost_mult=3.0)),
    ("slip_0.01", dict(slip=0.01)), ("slip_0.02", dict(slip=0.02)),
    ("stop_slip_2bps", dict(stop_bps=2.0)), ("stop_slip_5bps", dict(stop_bps=5.0)),
    # extra, not in the brief: a plausible "realistic" bundle of the milder harsher settings
    ("combined_x2_0.01_2bps", dict(cost_mult=2.0, slip=0.01, stop_bps=2.0)),
]


def run_etf(s, hs):
    years = s.info["years_loaded"]
    res = {}
    base_setups = find_setups(s, BASE_PARAMS)
    base_trades = simulate(s, base_setups, 1)
    base_nets = [net_bps(t, hs) for t in base_trades]
    res["base"] = summarize(base_trades, base_nets, years)
    reasons = {}
    for t in base_trades:
        reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
    res["base"]["exit_reasons"] = reasons
    res["base"]["longs"] = sum(1 for t in base_trades if t["side"] == 1)
    for name, kw in PNL_CASES:
        res[name] = summarize(base_trades, [net_bps(t, hs, **kw) for t in base_trades], years)
    clean = [t for t in base_trades if not t["entry_past_stop"]]
    res["base"]["entry_past_stop_trades"] = len(base_trades) - len(clean)
    res["base"]["entry_past_stop_total_bps"] = round(sum(
        x for t, x in zip(base_trades, base_nets) if t["entry_past_stop"]), 1)
    res["base"]["exit_outside_bar_trades"] = sum(1 for t in base_trades if t["exit_outside_bar"])
    res["skip_entry_past_stop"] = summarize(clean, [net_bps(t, hs) for t in clean], years)
    res["skip_entry_past_stop_combined"] = summarize(
        clean, [net_bps(t, hs, cost_mult=2.0, slip=0.01, stop_bps=2.0) for t in clean], years)
    late = simulate(s, base_setups, 2)
    res["entry_one_bar_late"] = summarize(late, [net_bps(t, hs) for t in late], years)
    for name, change in NEIGHBOURS:
        p = dict(BASE_PARAMS, **change)
        tr = simulate(s, find_setups(s, p), p["delay"])
        res[name] = summarize(tr, [net_bps(t, hs) for t in tr], years)
    return res, base_trades, base_nets


# ----------------------------------------------------------------------------- report
CASE_GROUPS = [
    ("Base case (rule as written)", ["base"]),
    ("1. Costs x2 and x3 (half-spread)", ["costs_x2", "costs_x3"]),
    ("2. Extra slippage on every entry and exit (losing direction)", ["slip_0.01", "slip_0.02"]),
    ("3. Extra stop-exit slippage", ["stop_slip_2bps", "stop_slip_5bps"]),
    ("4. Entry one bar late", ["entry_one_bar_late"]),
    ("5. Neighbouring settings (one change at a time)", [n for n, _ in NEIGHBOURS]),
    ("Extra: combined costs x2 + $0.01 slippage + 2 bps stop slippage", ["combined_x2_0.01_2bps"]),
    ("Extra: fill artifact removed (skip trades whose entry is already past the protective stop)",
     ["skip_entry_past_stop", "skip_entry_past_stop_combined"]),
]


def fmt(x, nd=2):
    if x is None:
        return "n/a"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def stat_row(label, st):
    return (f"| {label} | {st['trades']} | {fmt(st['net_bps_per_trade'])} | {fmt(st['total_bps'], 1)} | "
            f"{fmt(st['t_stat'])} | {fmt(st['share_years_positive'])} | "
            f"{st['worst_year']} ({fmt(st['worst_year_bps'], 1)}) |")


HDR = ("| {} | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |\n"
       "|---|---|---|---|---|---|---|")


def verdict(results, conc, risk, base_list):
    lines = []
    keep, lose = [], []
    for e in base_list:
        r = results[e]
        comb = r["combined_x2_0.01_2bps"]
        ok = comb["trades"] > 0 and comb["net_bps_per_trade"] > 0
        strong = ok and (comb["t_stat"] or 0) >= 2
        late_ok = r["entry_one_bar_late"]["net_bps_per_trade"] > 0
        tag = f"{e} ({fmt(comb['net_bps_per_trade'])} bps/trade, t={fmt(comb['t_stat'])}, late entry {fmt(r['entry_one_bar_late']['net_bps_per_trade'])})"
        (keep if ok else lose).append((tag, strong, late_ok))
    lines.append("**Edge under harsher, realistic conditions** (judged on the combined case: costs x2, "
                 "$0.01 extra slippage on entry and exit, 2 bps extra on stop exits; and on the late entry):")
    if keep:
        lines.append("- Still positive: " + "; ".join(
            t + ("" if s else " - positive but t < 2, not clearly distinguishable from zero")
            + ("" if lo else " - but negative with a one-bar-late entry") for t, s, lo in keep) + ".")
    if lose:
        lines.append("- Not positive: " + "; ".join(t for t, _, _ in lose) + ".")
    lines.append("")
    lines.append("**Knife-edge check on the settings** (8 neighbouring settings per ETF):")
    for e in base_list:
        r = results[e]
        b = r["base"]["net_bps_per_trade"]
        vals = [r[n]["net_bps_per_trade"] for n, _ in NEIGHBOURS]
        pos = sum(1 for v in vals if v > 0)
        med = statistics.median(vals)
        worst_name = min(NEIGHBOURS, key=lambda x: r[x[0]]["net_bps_per_trade"])[0]
        knife = pos < len(vals) or (b > 0 and med < 0.5 * b)
        lines.append(f"- {e}: base {fmt(b)} bps/trade; {pos}/8 neighbours positive, median {fmt(med)}, "
                     f"worst {worst_name} {fmt(r[worst_name]['net_bps_per_trade'])}. "
                     + ("Looks fragile (a neighbour loses money or the median neighbour keeps under half the edge)."
                        if knife else "Robust to these nudges."))
    lines.append("")
    lines.append("**Other worries** (flags raised by fixed thresholds):")
    flagged = False
    for e in base_list:
        r, c, k = results[e]["base"], conc.get(e, {}), risk.get(e, {})
        notes = []
        if r["trades"] < 100:
            notes.append(f"only {r['trades']} trades in 9 years")
        if r["share_years_positive"] is not None and r["share_years_positive"] < 0.67:
            notes.append(f"only {fmt(r['share_years_positive'])} of years positive")
        if c.get("best_5pct_share_of_total") is not None and c["best_5pct_share_of_total"] > 1.0:
            notes.append(f"best 5% of trades exceed the whole total ({fmt(c['best_5pct_share_of_total'])}x); the rest lose money")
        if c.get("best_10_days_share_of_total") is not None and c["best_10_days_share_of_total"] > 0.5:
            notes.append(f"best 10 days are {fmt(c['best_10_days_share_of_total'])} of the total")
        if r["total_bps"] > 0 and k.get("shuffled_p95_max_dd_bps") and k["shuffled_p95_max_dd_bps"] > 0.5 * r["total_bps"]:
            notes.append(f"95th-pct shuffled drawdown {fmt(k['shuffled_p95_max_dd_bps'], 1)} bps is over half the 9-year total")
        if r["total_bps"] <= 0:
            notes.append("base case itself is not positive")
        if r.get("entry_past_stop_trades"):
            cl = results[e]["skip_entry_past_stop"]
            notes.append(f"{r['entry_past_stop_trades']} trades enter already past their stop and book "
                         f"{fmt(r['entry_past_stop_total_bps'], 1)} bps that a real order could not get; without them "
                         f"{fmt(cl['net_bps_per_trade'])} bps/trade (t={fmt(cl['t_stat'])})")
        if notes:
            flagged = True
            lines.append(f"- {e}: " + "; ".join(notes) + ".")
    if not flagged:
        lines.append("- None of the fixed thresholds tripped.")
    lines.append("")
    lines.append("Read these flags as prompts to look at the tables, not as a final judgement; "
                 "the text above is produced by fixed rules from the numbers.")
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    all_hs = dict(BASE_ETFS, **EXTRA_ETFS)
    results, conc, risk, data_info, skipped = {}, {}, {}, {}, []
    portfolio_trades, portfolio_nets = [], []
    rnd = random.Random(SEED)
    for etf, hs in all_hs.items():
        s = load_series(a.data, etf)
        if not s.info["years_loaded"]:
            skipped.append(etf)
            print(f"{etf}: no files, skipped", file=sys.stderr)
            continue
        data_info[etf] = s.info
        if etf in BASE_ETFS:
            res, tr, nets = run_etf(s, hs)
            portfolio_trades += tr; portfolio_nets += nets
        else:
            tr = simulate(s, find_setups(s, BASE_PARAMS), 1)
            nets = [net_bps(t, hs) for t in tr]
            res = {"base": summarize(tr, nets, s.info["years_loaded"])}
        results[etf] = res
        conc[etf] = concentration(tr, nets)
        risk[etf] = order_risk(nets, rnd)
        print(f"{etf}: {len(tr)} base trades, {time.time() - t0:.0f}s", file=sys.stderr)
    if portfolio_trades:
        conc["BASE5_COMBINED"] = concentration(portfolio_trades, portfolio_nets)

    base_list = [e for e in BASE_ETFS if e in results]
    extra_list = [e for e in EXTRA_ETFS if e in results]
    out = {
        "rule": "climax-range fade Q60f_5, rebuilt independently from spec.md",
        "years": [YEARS[0], YEARS[-1]],
        "half_spreads": all_hs, "base_params": BASE_PARAMS,
        "shuffles": SHUFFLES, "seed": SEED,
        "readings": READINGS,
        "skipped_etfs": skipped, "data_info": data_info,
        "results": results, "concentration": conc, "order_risk": risk,
        "runtime_seconds": round(time.time() - t0, 1),
    }
    with open(os.path.join(a.out, "stress-results.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)

    md = ["# Stress test: climax-range fade (Q60f_5)", "",
          f"Design years 2016-2024 only. Rule rebuilt independently from spec.md. "
          f"Net bps after costs; t = mean / standard error. Runtime {out['runtime_seconds']} s.", ""]
    if skipped:
        md += [f"Skipped (no files): {', '.join(skipped)}.", ""]
    for title, cases in CASE_GROUPS:
        md += [f"## {title}", ""]
        for e in base_list:
            if len(cases) > 1:
                md += [f"**{e}**", "", HDR.format("case")]
                for cname in cases:
                    md.append(stat_row(cname, results[e][cname]))
                md.append("")
        if len(cases) == 1:
            md.append(HDR.format("ETF"))
            for e in base_list:
                md.append(stat_row(e, results[e][cases[0]]))
            md.append("")
        if title.startswith("Base"):
            md.append("Exit reasons (base): " + "; ".join(
                f"{e} {results[e]['base']['exit_reasons']}" for e in base_list))
            md.append("")
            md.append("Fill artifact (base): trades whose entry is already past the protective stop "
                      "(long entry below the stop, short above). The rule as written skips only entry = stop, "
                      "so these trades 'exit' at the stop in the entry bar, a price better than the entry and "
                      "often outside anything that bar traded. On a pure random walk this alone produced a "
                      "large fake edge in my tests.")
            md.append("")
            md.append("| ETF | trades past stop | their total bps | share of base total | exits priced outside the exit bar |")
            md.append("|---|---|---|---|---|")
            for e in base_list:
                b = results[e]["base"]
                sh = fmt(round(b["entry_past_stop_total_bps"] / b["total_bps"], 3)) if b["total_bps"] > 0 else "n/a"
                md.append(f"| {e} | {b['entry_past_stop_trades']} | {fmt(b['entry_past_stop_total_bps'], 1)} | {sh} | {b['exit_outside_bar_trades']} |")
            md.append("")
    md += ["## 6. Other ETFs, base rule", ""]
    if extra_list:
        md.append(HDR.format("ETF"))
        for e in extra_list:
            md.append(stat_row(f"{e} (half-spread ${EXTRA_ETFS[e]})", results[e]["base"]))
    else:
        md.append("No files for XLK, XLF or XLE.")
    md += ["", "## 7. Order risk (1,000 shuffles of the base-case trade order, seed fixed)", "",
           "| ETF | real-order max DD bps | shuffled median DD | shuffled 95th-pct DD | real longest losing streak | shuffled median streak | shuffled 95th-pct streak | total bps |",
           "|---|---|---|---|---|---|---|---|"]
    for e in base_list + extra_list:
        k = risk[e]
        md.append(f"| {e} | {fmt(k['real_order_max_dd_bps'], 1)} | {fmt(k['shuffled_median_max_dd_bps'], 1)} | "
                  f"{fmt(k['shuffled_p95_max_dd_bps'], 1)} | {k['real_order_longest_losing_streak']} | "
                  f"{fmt(k['shuffled_median_longest_losing_streak'])} | {fmt(k['shuffled_p95_longest_losing_streak'])} | "
                  f"{fmt(k['total_bps'], 1)} |")
    md += ["", "## 8. Concentration (base case)", "",
           "| ETF | total bps | best 5% (n) share | total without best 5% | bps/trade without | best 10 days share | total without best 10 days | bps/trade without |",
           "|---|---|---|---|---|---|---|---|"]
    for e in base_list + extra_list + (["BASE5_COMBINED"] if "BASE5_COMBINED" in conc else []):
        c = conc[e]
        if not c.get("trades"):
            md.append(f"| {e} | no trades | | | | | | |")
            continue
        md.append(f"| {e} | {fmt(c['total_bps'], 1)} | {fmt(c['best_5pct_share_of_total'])} ({c['best_5pct_count']}) | "
                  f"{fmt(c['without_best_5pct_total_bps'], 1)} | {fmt(c['without_best_5pct_bps_per_trade'])} | "
                  f"{fmt(c['best_10_days_share_of_total'])} | {fmt(c['without_best_10_days_total_bps'], 1)} | "
                  f"{fmt(c['without_best_10_days_bps_per_trade'])} |")
    md += ["", "Shares are n/a when the total is not positive. BASE5_COMBINED pools the five base ETFs by date.", "",
           "## Verdict", ""]
    md += verdict(results, conc, risk, base_list)
    md += ["", "## Readings of the spec used here", ""] + [f"- {r}" for r in READINGS]
    with open(os.path.join(a.out, "stress-summary.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"done in {time.time() - t0:.0f}s", file=sys.stderr)


READINGS = [
    "The bar series holds every regular-hours bar loaded (2016-2024), including days with fewer than 75 bars; "
    "such days feed the average range and the 'previous bar' but are never traded.",
    "Bars are counted by position in that series (missing bars are simply absent): 'j-1', 'j-2', "
    "'2 to 24 bars after' and 'the next bar' are series positions, not clock slots.",
    "The 22nd-bar rule (index >= avg length + 1, so 22nd for 20) skips such a bar rather than ending the day's "
    "pair walk; it only touches the first day of data.",
    "Pair walk and signal search stop at the first bar that is not today's, starts after 14:55, or is the "
    "day's last bar.",
    "Prices are compared with a 1e-9 tolerance so cent steps are not lost to float error.",
    "If the 15:55 bar is missing the trade exits at the close of the last bar held (reason close_fallback).",
    "Late entry: the same signal; the stop order is live only on the second bar after the signal bar, which "
    "must exist today and start before 15:55; management starts at that bar.",
    "Slippage stresses change only the fill and exit prices used for P&L, not which trades are taken; cost "
    "stays 2 x half-spread / filled entry. Stop slippage in bps applies to exits by the protective stop only.",
    "Neighbour settings for the average length move the 22nd-bar rule with it (avg length + 2).",
    "Share of years positive counts every design year with a file, so a year with no trades counts as not positive.",
    "Best 10 days per ETF equal its best 10 trades (one trade a day); BASE5_COMBINED pools ETFs by date.",
    "The combined case (costs x2 + $0.01 + 2 bps stop) is an extra, not in the brief.",
]

if __name__ == "__main__":
    main()
