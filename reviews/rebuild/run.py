"""Independent rebuild of the climax-range fade (lead Q60f_5) from spec.md alone.

Run: python -I run.py --data <dir> --out <dir>
Standard library only. Reads <data>/5min/<ETF>/<YEAR>.csv for 2016..2024 only.
"""
import argparse
import csv
import os
from datetime import datetime
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
ETFS = ["SPY", "QQQ", "IWM", "GLD", "UNG"]
YEARS = range(2016, 2025)          # design years only; 2025+ is never opened
HALF_SPREAD = {"SPY": 0.005, "QQQ": 0.005, "IWM": 0.005, "UNG": 0.005, "GLD": 0.02}
TICK = 0.01
MIN_BARS = 75                      # a day is used only with >= 75 of 78 bars
LAST_SIGNAL_SLOT = 65              # 14:55
LAST_MANAGE_SLOT = 76              # 15:50
CLOSE_SLOT = 77                    # 15:55
AVG_N = 20
MIN_PAIR_INDEX = 21                # pair's 2nd bar must be at least the 22nd bar (0-based 21)


def load(data_dir, sym):
    """Return list of days: (date, [(slot, o, h, l, c), ...]) for used days, in time order."""
    bars = {}
    for y in YEARS:
        path = os.path.join(data_dir, "5min", sym, f"{y}.csv")
        if not os.path.isfile(path):
            continue
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                ts = datetime.fromisoformat(r["ts"].strip())
                if ts.tzinfo is None:          # not expected; treat a naive time as New York time
                    ts = ts.replace(tzinfo=NY)
                t = ts.astimezone(NY)
                mins = t.hour * 60 + t.minute - (9 * 60 + 30)
                if t.second or t.microsecond or mins < 0 or mins % 5 or mins >= 390:
                    continue                    # outside regular hours or off the 5-minute grid
                key = (t.date(), mins // 5)
                if key in bars:
                    continue                    # duplicate timestamp: keep the first
                bars[key] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
    days = {}
    for (d, slot), v in bars.items():
        days.setdefault(d, []).append((slot,) + v)
    out = []
    for d in sorted(days):
        b = sorted(days[d])
        if len(b) >= MIN_BARS:
            out.append((d, b))
    return out


def good_bull(o, h, l, c):
    r = h - l
    return r > 0 and abs(c - o) >= 0.4 * r and c > o and (c - l) >= (2.0 / 3.0) * r


def good_bear(o, h, l, c):
    r = h - l
    return r > 0 and abs(c - o) >= 0.4 * r and c < o and (h - c) >= (2.0 / 3.0) * r


def body_sign(o, c):
    return 1 if c > o else (-1 if c < o else 0)


def run_symbol(sym, days):
    # flatten into one continuous series of used days
    S, O, H, L, C, DAY = [], [], [], [], [], []
    bounds = []
    for di, (d, b) in enumerate(days):
        s = len(S)
        for slot, o, h, l, c in b:
            S.append(slot); O.append(o); H.append(h); L.append(l); C.append(c); DAY.append(di)
        bounds.append((d, s, len(S)))
    n = len(S)
    R = [H[i] - L[i] for i in range(n)]
    AVG = [0.0] * n
    for i in range(n):
        a = max(0, i - AVG_N + 1)
        w = R[a:i + 1]
        AVG[i] = sum(w) / len(w)

    hs = HALF_SPREAD[sym]
    trades = []
    for d, s, e in bounds:
        def usable(i):
            # today's bar, starts at or before 14:55, and a later bar exists today
            return s <= i < e - 1 and S[i] <= LAST_SIGNAL_SLOT

        # 1. the first climax pair of the day
        j = None
        for jj in range(s, e):
            if not usable(jj):
                break
            if jj < MIN_PAIR_INDEX:
                continue
            a2 = 2.0 * AVG[jj - 2]
            if R[jj] >= a2 and R[jj - 1] >= a2:
                b1, b0 = body_sign(O[jj], C[jj]), body_sign(O[jj - 1], C[jj - 1])
                if b1 != 0 and b0 != 0 and b1 != b0:
                    j = jj
                    break
        if j is None:
            continue
        ph = max(H[j], H[j - 1])
        pl = min(L[j], L[j - 1])
        mid = (ph + pl) / 2.0

        # 3. the signal: bars j+2 .. j+24 (series order)
        k, side = None, 0
        for kk in range(j + 2, j + 25):
            if not usable(kk):
                break
            o, h, l, c = O[kk], H[kk], L[kk], C[kk]
            if good_bear(o, h, l, c) and h >= ph - 0.25 * AVG[kk]:
                k, side = kk, -1
                break
            if good_bull(o, h, l, c) and l <= pl + 0.25 * AVG[kk]:
                k, side = kk, 1
                break
        if k is None:
            continue

        # orders: entry live during the next bar only
        m = k + 1
        if m >= e or S[m] >= CLOSE_SLOT:
            continue
        if side == 1:
            trig = H[k] + TICK
            if not H[m] >= trig:
                continue
            entry = max(trig + TICK, O[m])
            stop = pl - TICK
            if entry == stop or mid <= entry:
                continue
        else:
            trig = L[k] - TICK
            if not L[m] <= trig:
                continue
            entry = min(trig - TICK, O[m])
            stop = ph + TICK
            if entry == stop or mid >= entry:
                continue
        target = mid

        # managing the trade
        exit_px, exit_slot = None, None
        last_i = None
        for i in range(m, e):
            if S[i] > LAST_MANAGE_SLOT:
                break
            last_i = i
            if side == 1:
                if L[i] <= stop:
                    exit_px = stop - TICK if i == m else min(stop - TICK, O[i])
                    exit_slot = S[i]
                    break
                if i != m and H[i] >= target + TICK:
                    exit_px = max(target, O[i])
                    exit_slot = S[i]
                    break
            else:
                if H[i] >= stop:
                    exit_px = stop + TICK if i == m else max(stop + TICK, O[i])
                    exit_slot = S[i]
                    break
                if i != m and L[i] <= target - TICK:
                    exit_px = min(target, O[i])
                    exit_slot = S[i]
                    break
        if exit_px is None:
            if S[e - 1] == CLOSE_SLOT:
                exit_px, exit_slot = O[e - 1], CLOSE_SLOT
            else:   # 15:55 bar missing: close of the day's last bar
                exit_px, exit_slot = C[last_i], S[last_i]

        net = side * (exit_px - entry) / entry * 10000.0 - 2.0 * hs / entry * 10000.0
        trades.append({
            "symbol": sym, "day": d.isoformat(), "side": side,
            "entry_slot": S[m], "exit_slot": exit_slot,
            "entry_px": entry, "exit_px": exit_px, "net_bps": net,
        })
    return trades


AMBIGUITIES = [
    ("Days with fewer than 75 bars", "Dropped from the whole series: their bars feed neither the 20-bar average nor the 'previous bar' of a pair."),
    ("Missing bars and 'bars 2 to 24 after bar j', 'next bar', 'the bar just before'",
     "Counted over bars that exist in the series (index), not over clock slots. 'Yesterday's last bar' is the last existing bar of the previous used day."),
    ("22nd-bar rule", "Applied as a skip (try the next bar), not as the 'stop' of the pair walk; it only bites on the first day of the data."),
    ("Average range at j-2", "Series bar j-2 (may be yesterday's); the 20-bar window also spans previous days, fewer than 20 only at the very start."),
    ("Pair test", "Both ranges >= 2 x avg(j-2) (>=, not >); bar j-1 need not itself be 'usable'."),
    ("Signal window", "Stops at the first bar that is not today's, starts after 14:55, or is the day's last existing bar."),
    ("Entry bar after a gap", "The next existing bar; no trade if it starts at 15:55."),
    ("15:55 bar missing", "Exit at the close of the last bar managed (spec does not say)."),
    ("Managing over missing bars", "Only existing bars from the entry bar to 15:50 are checked."),
    ("Float comparisons", "Prices are not rounded to cents; all tests use plain float >=, <=, == (entry == stop is exact)."),
    ("Win rate", "Share of trades with net_bps > 0 (after cost)."),
    ("Timestamps", "Converted to New York time; bars off the 5-minute grid or outside 09:30-15:55 are dropped; duplicate timestamps keep the first row; a naive timestamp is read as New York time."),
    ("Year boundaries", "The series runs on across years (Dec 31 bars feed Jan 2), starting with the 2016 file."),
]


def fmt(x):
    return f"{x:.6f}"


def write_outputs(out_dir, trades, symbols_seen):
    os.makedirs(out_dir, exist_ok=True)
    cols = ["symbol", "day", "side", "entry_slot", "exit_slot", "entry_px", "exit_px", "net_bps"]
    with open(os.path.join(out_dir, "rebuild-trades.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for t in trades:
            w.writerow([t["symbol"], t["day"], t["side"], t["entry_slot"], t["exit_slot"],
                        fmt(t["entry_px"]), fmt(t["exit_px"]), fmt(t["net_bps"])])
    lines = ["# Rebuild summary (climax-range fade, from spec.md)", "",
             "Design years 2016-2024 only. net bps after cost.", "",
             "| ETF | trades | total net bps | net bps/trade | win rate |",
             "|---|---|---|---|---|"]
    by_year = {}
    for sym in ETFS:
        ts = [t for t in trades if t["symbol"] == sym]
        nt = len(ts)
        tot = sum(t["net_bps"] for t in ts)
        per = tot / nt if nt else 0.0
        win = sum(1 for t in ts if t["net_bps"] > 0) / nt if nt else 0.0
        note = "" if sym in symbols_seen else " (no data)"
        lines.append(f"| {sym}{note} | {nt} | {tot:.1f} | {per:.2f} | {win:.1%} |")
        for t in ts:
            k = (sym, t["day"][:4])
            by_year[k] = by_year.get(k, 0.0) + t["net_bps"]
    lines += ["", "## Total net bps by year", "",
              "| ETF | " + " | ".join(str(y) for y in YEARS) + " |",
              "|---|" + "---|" * len(YEARS)]
    for sym in ETFS:
        lines.append(f"| {sym} | " + " | ".join(f"{by_year.get((sym, str(y)), 0.0):.1f}" for y in YEARS) + " |")
    lines += ["", "## Ambiguities in the spec and the reading chosen", ""]
    for a, b in AMBIGUITIES:
        lines.append(f"- **{a}**: {b}")
    with open(os.path.join(out_dir, "rebuild-summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    trades, seen = [], set()
    for sym in ETFS:
        days = load(args.data, sym)
        if days:
            seen.add(sym)
        trades.extend(run_symbol(sym, days))
    write_outputs(args.out, trades, seen)
    print(f"{len(trades)} trades written to {args.out}")


if __name__ == "__main__":
    main()
