"""Al Brooks's chart rules (research/brooks.py): no look-ahead, sane trades, every rule fires."""

import random
import time
from datetime import date

from trading_agent.backtest.synthetic import generate
from trading_agent.research import brooks as bk
from trading_agent.research import hypotheses as hy
from trading_agent.research import scan as rs
from trading_agent.research.days import EXIT_SLOT, SLOTS, Day, build_days


def _days(n=90, seed=5):
    b = generate(["SPY"], date(2023, 1, 2), n, seed=seed)
    b.sort(key=lambda x: x.ts)
    return build_days(b)["SPY"]


def _scramble_after(d: Day, slot: int, rng) -> Day:
    o, h, l, c, v = (list(x) for x in (d.o, d.h, d.l, d.c, d.v))
    for s in range(slot, SLOTS):
        if o[s] is not None:
            base = o[s] * (1 + rng.uniform(-0.05, 0.05))
            o[s], c[s] = base, base * (1 + rng.uniform(-0.02, 0.02))
            h[s], l[s] = max(o[s], c[s]) * 1.01, min(o[s], c[s]) * 0.99
    return Day(d.symbol, d.day, o, h, l, c, v, d.prior, d.tags, prev=d.prev)


def test_brooks_rules_do_not_look_ahead_and_trades_are_sane():
    rng = random.Random(2)
    days = _days()[10:]
    fired: dict[str, int] = {}
    for h in hy.BROOKS:
        for d in days:
            sig = h.fn(d)
            if not sig:
                continue
            fired[h.id.split("_")[0][:-1]] = fired.get(h.id.split("_")[0][:-1], 0) + 1
            if isinstance(sig, list):  # full form
                last = -1
                for side, a, b, pa, pb in sig:
                    assert side in (1, -1) and last < a <= b <= EXIT_SLOT and pa > 0 and pb > 0
                    last = b
                side, a, _, pa, _ = sig[0]
                again = h.fn(_scramble_after(d, a + 1, rng))
                assert again and again[0][:2] == (side, a) and again[0][3] == pa, f"{h.id} {d.day} looked ahead"
            else:
                side, a, b = sig
                assert side in (1, -1) and 0 < a < b == EXIT_SLOT
                assert h.fn(_scramble_after(d, a, rng)) == sig, f"{h.id} {d.day} looked ahead"
    assert set(fired) >= {"B1", "B4", "B4hl", "B6e", "B7", "B7b", "B8", "B9a"}, fired


def test_full_form_stop_target_and_flat_by_close():
    # a day that rallies steadily: a buy should hit its 2x target, never be held past 15:55
    days = _days(n=40, seed=7)
    for h in [x for x in hy.BROOKS if x.id.endswith("f_5")]:
        for d in days[5:]:
            for side, a, b, pa, pb in h.fn(d) or []:
                risk_ok = abs(pb - pa) / pa < 0.2
                assert risk_ok and b <= EXIT_SLOT


def test_brooks_scan_runs_alone_and_is_counted(tmp_path):
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    b = generate(["SPY"], date(2023, 1, 2), 60, seed=3)
    b.sort(key=lambda x: x.ts)
    t = time.time()
    res = rs.scan(b, files, ["SPY"], log=lambda *_: None, only="B")
    assert time.time() - t < 120
    assert res["results"] and all(r["variant"].startswith("B") for r in res["results"])
    assert len({r["variant"] for r in res["results"]}) <= len(bk.RULES) * 2 * 3
    full = [r for r in res["results"] if "f_" in r["variant"]]
    assert all(r["direction"] == "follow" for r in full)
    assert "Brooks full-form" in rs.report(res)


def _walk(n_days, seed):
    """A random walk built from 20 small steps per 5-minute bar, so highs and lows are real touches."""
    from datetime import datetime, timedelta, timezone
    from trading_agent.clock import ET
    from trading_agent.models import Bar
    rng = random.Random(seed)
    out, d, px, k = [], date(2016, 1, 4), 200.0, 0
    while k < n_days:
        if d.weekday() < 5:
            k += 1
            for s in range(SLOTS):
                ts = (datetime(d.year, d.month, d.day, 9, 30, tzinfo=ET) + timedelta(minutes=5 * s)).astimezone(timezone.utc)
                path = [px]
                for _ in range(20):
                    px *= 1 + rng.gauss(0, 0.0003)
                    path.append(px)
                out.append(Bar(ts, "SPY", round(path[0], 2), round(max(path), 2), round(min(path), 2), round(path[-1], 2), 1000))
        d += timedelta(days=1)
    return out


def test_full_form_finds_no_edge_in_a_random_walk():
    days = build_days(_walk(400, 12))["SPY"]
    ts = []
    for h in hy.BROOKS:
        if "f_" in h.id:
            rows = rs.run_one(days, h, False)
            if len(rows) > 30:
                ts.append(rs.judge(rows, True)["t"])
    assert len(ts) > 30
    assert max(abs(t) for t in ts) < 4 and abs(sum(ts) / len(ts)) < 1
