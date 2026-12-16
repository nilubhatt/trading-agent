"""Our own engine's trade list for the climax-range fade (Q60f_5), design years only (2016-2024),
so the rebuild reviewer's trades can be compared one by one. Not shown to the reviewers."""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from trading_agent.backtest.data import csv_to_bars          # noqa: E402
from trading_agent.research import hypotheses as hy          # noqa: E402
from trading_agent.research.days import build_days           # noqa: E402
from trading_agent.research.ladder import _trades            # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data")
ap.add_argument("--out")
a = ap.parse_args()
h = next(x for v, x, skip in hy.variants() if v == "Q60f_5" and not skip)
out = Path(a.out)
with open(out / "ours-trades.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["symbol", "day", "side", "entry_slot", "exit_slot", "net_bps"])
    for sym in ("SPY", "QQQ", "IWM", "GLD", "UNG"):
        bars = []
        for y in range(2016, 2025):
            p = Path(a.data) / "5min" / sym / f"{y}.csv"
            if p.exists():
                bars += csv_to_bars(p.read_text())
        days = build_days(bars)[sym]
        tr = _trades(days, h)
        for day, sd, s0, s1, bps in tr:
            w.writerow([sym, day, sd, s0, s1, round(bps, 4)])
        print(sym, len(tr), round(sum(t[4] for t in tr), 1))
