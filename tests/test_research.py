"""Our own pattern research: the vault, the event calendar, the sources' parsers, no look-ahead,
and the luck checks."""
import io
import json
import random
import zipfile
from datetime import date, datetime, timedelta, timezone

import pytest

from trading_agent.backtest.synthetic import generate
from trading_agent.clock import ET
from trading_agent.models import Bar
from trading_agent.research import calendar as cal
from trading_agent.research import hypotheses as hy
from trading_agent.research import scan as rs
from trading_agent.research import sources, vault
from trading_agent.research.days import EXIT_SLOT, SLOTS, Day, build_days
from trading_agent.storage import LocalFileStore

SYMS = ["SPY", "QQQ"]


def _bars(start=date(2023, 1, 2), n=120, seed=1, syms=SYMS):
    b = generate(syms, start, n, seed=seed)
    b.sort(key=lambda x: (x.ts, x.symbol))
    return b


# -- vault -------------------------------------------------------------------------------------------
def test_vault_keeps_2025_onward_out_of_design():
    bars = _bars(date(2024, 12, 2), 40)
    d = vault.design_only(bars)
    assert d and all(b.ts.year == 2024 or b.ts.month == 12 for b in d)
    assert all(b.ts < datetime(2025, 1, 1, 6, tzinfo=timezone.utc) for b in d)
    with pytest.raises(vault.VaultLocked):
        vault.assert_design(["2024-12-31", "2025-01-02"])


def test_vault_gives_each_candidate_one_run(tmp_path):
    files = LocalFileStore(tmp_path)
    vault.check_unused(files, ["C02_15|SPY"])
    vault.log_runs(files, [{"candidate": "C02_15|SPY", "result": "x"}])
    with pytest.raises(vault.VaultLocked):
        vault.check_unused(files, ["C02_15|SPY", "C13|QQQ"])
    vault.check_unused(files, ["C13|QQQ"])


def test_scan_refuses_vault_bars():
    with pytest.raises(vault.VaultLocked):
        rs.scan(_bars(date(2024, 12, 16), 20), None, SYMS, log=lambda *_: None)


# -- calendar ----------------------------------------------------------------------------------------
def _sessions(y):
    d, out = date(y, 1, 1), []
    hol = cal.federal_holidays(y)
    while d.year == y:
        if d.weekday() < 5 and d not in hol:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def test_fomc_list_and_rule_tags():
    f = cal.fomc_days()
    assert sum(1 for d, k in f.items() if d.startswith("2016") and k == "scheduled") == 8
    assert f["2020-03-15"] == "unscheduled" and f["2024-11-07"] == "scheduled"
    t = cal.rule_tags(_sessions(2023))
    assert "fomc" in t["2023-12-13"] and "fomc_next_day" in t["2023-12-14"]
    assert "opex" in t["2023-03-17"] and "quad_witching" in t["2023-03-17"]
    assert "opex" in t["2023-04-21"] and "quad_witching" not in t["2023-04-21"]
    assert "eia_gas" in t["2023-03-09"]
    assert not any("eia_gas" in t.get(d, {}) for d in ("2023-11-20", "2023-11-21", "2023-11-22"))  # Thanksgiving week
    assert "eia_gas" not in t["2023-07-06"]  # July 4 week left out
    assert "baker_hughes" in t["2023-03-10"]
    assert "month_end" in t["2023-03-31"] and t["2023-04-03"]["month_start"]["n"] == 1


def test_federal_holidays():
    h = cal.federal_holidays(2023)
    assert date(2023, 11, 23) in h and date(2023, 6, 19) in h and date(2023, 1, 16) in h
    assert date(2022, 12, 26) in cal.federal_holidays(2022)  # Christmas on a Sunday


def test_fetched_tags_are_used_only_once_public(tmp_path):
    files = LocalFileStore(tmp_path)
    files.write(f"{cal.EVENTS_DIR}/earnings-8k.json", json.dumps({"filings": [
        {"ticker": "AAPL", "date": "2023-02-02", "time": "16:30"},
        {"ticker": "JPM", "date": "2023-01-13", "time": "06:55"},
        {"ticker": "XOM", "date": "2023-01-31", "time": "11:00"}]}))
    files.write(f"{cal.EVENTS_DIR}/bls-releases.json", json.dumps({"cpi": ["2023-01-12"], "jobs": ["2023-02-03"]}))
    tags, notes = cal.build(_sessions(2023), files)
    assert "earnings_mega_tech" in tags["2023-02-03"] and "earnings_mega_tech" not in tags["2023-02-02"]
    assert "earnings_banks" in tags["2023-01-13"]
    assert "earnings_energy_intraday" in tags["2023-01-31"]
    assert "cpi" in tags["2023-01-12"] and "jobs" in tags["2023-02-03"]
    assert notes["insider"] == "not fetched yet"


def test_insider_tag_uses_only_earlier_filing_days():
    sessions = _sessions(2023)
    daily = {d: {"buy_issuers": 10} for d in sessions}
    daily["2023-06-14"] = {"buy_issuers": 99}
    tags = {d: {} for d in sessions}
    cal.tag_insider(tags, daily, window=60, min_hist=30)
    assert "insider_buy_high" in tags["2023-06-15"] and "insider_buy_high" not in tags["2023-06-14"]


# -- source parsers ----------------------------------------------------------------------------------
def test_parse_bls_archive():
    html = '<a href="/news.release/archives/cpi_01152016.pdf">x</a> <a href="archives/cpi_02192016.htm">' \
           '<a href="archives/empsit_02052016.htm">'
    assert sources.parse_bls_archive(html, "cpi") == ["2016-01-15", "2016-02-19"]
    assert sources.parse_bls_archive(html, "empsit") == ["2016-02-05"]


def test_earnings_rows_keep_8k_item_202_in_eastern_time():
    sub = {"form": ["8-K", "4", "8-K"], "items": ["2.02,9.01", "", "5.02"],
           "acceptanceDateTime": ["2024-02-01T16:30:42.000Z", "2024-02-02T18:00:00.000Z", "2024-02-03T08:00:00.000Z"]}
    assert sources.earnings_rows(sub, "AAPL") == [{"ticker": "AAPL", "date": "2024-02-01", "time": "16:30"}]


def test_insider_daily_from_zip():
    sub = "ACCESSION_NUMBER\tFILING_DATE\tDOCUMENT_TYPE\tISSUERCIK\n1\t31-MAR-2016\t4\t100\n2\t31-MAR-2016\t4\t200\n" \
          "3\t01-APR-2016\t3\t300\n4\t31-MAR-2016\t4\t100\n"
    tr = "ACCESSION_NUMBER\tTRANS_CODE\tTRANS_SHARES\tTRANS_PRICEPERSHARE\n1\tP\t100\t10\n2\tS\t50\t20\n" \
         "3\tP\t1\t1\n4\tP\t10\t10\n"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("SUBMISSION.tsv", sub)
        z.writestr("NONDERIV_TRANS.tsv", tr)
    out = sources.insider_daily_from_zip(buf.getvalue())
    assert out == {"2016-03-31": {"buy_issuers": 1, "buy_usd": 1100, "sell_usd": 1000}}


def test_fomc_page_days():
    html = "January 26-27* ... March 15-16 ... April/May 30-1"
    got = sources.fomc_page_days(html, 2016)
    assert "2016-01-27" in got and "2016-03-16" in got


# -- no look-ahead -----------------------------------------------------------------------------------
def _scramble_after(d: Day, slot: int, rng) -> Day:
    o, h, l, c, v = (list(x) for x in (d.o, d.h, d.l, d.c, d.v))
    for s in range(slot, SLOTS):
        if o[s] is not None:
            base = o[s] * (1 + rng.uniform(-0.05, 0.05))
            o[s], c[s] = base, base * (1 + rng.uniform(-0.02, 0.02))
            h[s], l[s] = max(o[s], c[s]) * 1.01, min(o[s], c[s]) * 0.99
    return Day(d.symbol, d.day, o, h, l, c, v, d.prior, d.tags)


def test_no_rule_reads_bars_at_or_after_its_entry():
    rng = random.Random(4)
    days = build_days(_bars(n=60, seed=9))["SPY"][20:]
    fired = 0
    for h in hy.STAGE1:
        for d in days:
            sig = h.fn(d)
            if not sig:
                continue
            fired += 1
            side, entry, exit_ = sig
            assert 0 < entry < exit_ <= EXIT_SLOT or (entry == 1 and h.id == "C11")
            assert h.fn(_scramble_after(d, entry, rng)) == sig, f"{h.id} on {d.day} looked ahead"
    assert fired > 100


# -- luck checks -------------------------------------------------------------------------------------
def test_bh_q():
    q = rs.bh_q([0.01, 0.04, 0.03, 0.5])
    # sorted p: .01 .03 .04 .5 -> raw .04 .06 .0533 .5 -> monotone .04 .0533 .0533 .5
    assert q == pytest.approx([0.04, 0.05333, 0.05333, 0.5], rel=1e-3)


def _planted(n_days=2240, seed=3, edge=0.0006, start="2016-01-04"):
    """SPY bars where the last half hour follows the first half hour's direction (a planted edge)."""
    rng = random.Random(seed)
    out, d, px = [], date.fromisoformat(start), 200.0
    while len({b.ts.date() for b in out}) < n_days:
        if d.weekday() < 5:
            first = None
            for s in range(SLOTS):
                ts = (datetime(d.year, d.month, d.day, 9, 30, tzinfo=ET) + timedelta(minutes=5 * s)).astimezone(timezone.utc)
                drift = 0.0
                if s >= 72 and first is not None:
                    drift = edge * (1 if first > 0 else -1)
                r = rng.gauss(drift, 0.0012)
                o, c = px, px * (1 + r)
                out.append(Bar(ts, "SPY", o, max(o, c) * 1.0003, min(o, c) * 0.9997, c, 1000))
                px = c
                if s == 5:
                    first = px - out[-6].open
        d += timedelta(days=1)
    return out


def test_planted_edge_is_found_and_noise_is_not(tmp_path):
    files = LocalFileStore(tmp_path)
    res = rs.scan(_planted(), files, ["SPY"], log=lambda *_: None)
    c01b = next(r for r in res["results"] if r["variant"] == "C01b")
    assert c01b["candidate"] and c01b["direction"] == "follow", c01b
    assert not next(r for r in res["results"] if r["variant"] == "C12")["candidate"]  # ends at 14:00
    # (Brooks's stop-entry rules are checked on a proper random walk in test_brooks_rules.py: these
    # bars have fixed 3 bp wicks, which no real stop order could trade against)
    noise = rs.scan(_planted(seed=8, edge=0.0), None, ["SPY"], log=lambda *_: None, only="C")
    assert not [r["variant"] for r in noise["results"] if r["candidate"]]
    rs.log_trials(files, res)
    again = rs.scan(_planted(), files, ["SPY"], log=lambda *_: None)
    assert again["tests_counted"] == res["tests_counted"]  # a re-run replaces, it does not double count
    files.write(rs.TRIALS, files.read(rs.TRIALS) + "".join(
        json.dumps({"key": f"X{i}|SPY", "stage": 1, "p": 0.5}) + "\n" for i in range(2000)))
    more = rs.scan(_planted(), files, ["SPY"], log=lambda *_: None)
    assert more["tests_counted"] == res["tests_counted"] + 2000
    assert next(r for r in more["results"] if r["variant"] == "C01b")["q"] >= c01b["q"]
    assert "Chart-only pattern scan" in rs.report(more)


def test_event_footprints_run_on_design_years_and_refuse_the_vault():
    from trading_agent.research import case_studies as cs
    from trading_agent.research.vault import VaultLocked
    for e in cs.EVENTS:
        assert e.public[:4] <= "2024"
    bars = _planted(n_days=400, edge=0.0, seed=3, start="2023-06-01")
    res = cs.study(bars)
    names = {r["event"] for r in res["rows"]}
    assert "btc_etf" in names and "iran_oct2024" in names
    oct1 = [r for r in res["rows"] if r["event"] == "iran_oct2024"][0]
    assert oct1["reaction_day"] == "2024-10-01" and "hour_vol_z" in oct1
    assert "Each event" in cs.report(res, "x")
    late = _planted(n_days=30, edge=0.0, seed=3, start="2025-01-02")
    try:
        cs.study(late)
        assert False, "vault should be refused"
    except VaultLocked:
        pass
