"""The overnight hold on paper (plan: knowledge-base/plans/overnight-hold-paper-plan.md, with its corrections).

Off unless BOTH are true:
- the locked guardrails carry the overnight exception (OVERNIGHT_STRATEGY, OVERNIGHT_SYMBOLS and the two notional caps;
  while they are absent every cap reads 0 and nothing is bought), and
- the signed settings switch ``overnight_hold`` on for the ETF, approved in a named person's name.

The tested rule (knowledge-base/strategies/fresh_list_1, overnight_sizing): on an up-trend (the 15:55 price above a
100-day average that is higher than 20 sessions ago), buy at 15:55 and sell at the next open. Live:
- Evening step, 15:55-15:58 ET on an ordinary day only (no buy on a half day): a market buy of the locked per-fund
  amount, after the day's own trades in that ETF are flat. It bypasses, by design, the 15:30 no-new-entries time, the
  one-position-per-fund rule, the open-position cap and the quiet-market and news filters (they are for day trades);
  it never bypasses the guardrails: no buy on a halted day or account, or during a manual pause.
- Before the open (premarket run, 04:00-09:15 ET): a sale at the opening auction (time_in_force "opg").
- First minutes of the session: if a held fund is still held two minutes after the open, its auction sale is
  cancelled and a market sale is sent. New day trades in that fund wait until it is sold.
- Ledger: data/overnight/<buy day>.json, each night's fills beside the test's prices (the 15:55 bar's open, the
  9:30 bar's open). Buys stop for a review when a whole night loses more than 3.5% of what was held, or fills
  average more than 0.015% worse than the test over the last 10 or more nights.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, time, timedelta, timezone

from .. import guardrails
from .. import params as params_mod
from ..clock import ET

STRATEGY = "overnight_hold"
TESTED_SYMBOLS = ("SPY", "QQQ", "IWM")
BUY_FROM, BUY_UNTIL = time(15, 55), time(15, 58)
SELL_WAIT = timedelta(minutes=2)
HOLDINGS = "data/overnight/holdings.json"
FILLS = "data/overnight/fills.json"
REVIEW_NIGHT_SHARE = 0.035   # a whole night (all funds) losing more than 3.5% of what was held: just past the
#   worst night of 2016-2024 (3.3%); $1,019 at $9,700 a fund, $3,500 at $33,333 (the approved plan said $1,000 at
#   $5,000 a fund, a limit that never fired in 2016-2024)
FILL_TRIGGER = 0.00015
FILL_MIN_NIGHTS = 10
HISTORY_SESSIONS = 120
STOP_FILE = "data/overnight/stop.json"   # written on a review alert; buys wait until a person removes it


def caps(value: float | None = None) -> dict | None:
    """The locked overnight exception in dollars at the sizing ``value`` (the base unless growth is signed on), or
    None while it isn't in the guardrails."""
    name = getattr(guardrails, "OVERNIGHT_STRATEGY", None)
    base = float(getattr(guardrails, "SIZING_BASE_EQUITY", 0.0) or 0.0)
    v = float(value) if value else base
    per = float(math.floor(float(getattr(guardrails, "OVERNIGHT_MAX_SHARE_PER_SYMBOL", 0.0) or 0.0) * v))
    total = float(math.floor(float(getattr(guardrails, "OVERNIGHT_MAX_SHARE_TOTAL", 0.0) or 0.0) * v))
    syms = frozenset(getattr(guardrails, "OVERNIGHT_SYMBOLS", frozenset()) or frozenset())
    if name != STRATEGY or per <= 0 or total <= 0 or not syms:
        return None
    return {"per": per, "total": total, "symbols": syms}


def grows(params: dict, sym: str) -> bool:
    """A person signed this fund's hold to grow with the account (grow_with_account = 1)."""
    try:
        cfg = params_mod.resolve(params, sym)["strategies"].get(STRATEGY) or {}
        return int((cfg.get("params") or cfg).get("grow_with_account", 0) or 0) == 1
    except Exception:  # noqa: BLE001  unreadable = fixed dollars, the safe side
        return False


def sizing_caps(params: dict, funds: list[str], sizing_equity: float | None) -> dict | None:
    """Tonight's caps: grown with the checked account value only for funds signed to grow."""
    if sizing_equity and any(grows(params, s) for s in funds):
        c = caps(sizing_equity)
        b = caps()
        if c and b:
            c["per_fund"] = {s: (c["per"] if grows(params, s) else b["per"]) for s in funds}
            # each fund carries its own share of the total: a fund with growth off keeps the base's share
            n = len(funds) or 1
            c["total"] = float(math.floor(sum((c["total"] if grows(params, s) else b["total"]) for s in funds) / n))
        return c
    c = caps()
    if c:
        c["per_fund"] = {s: c["per"] for s in funds}
    return c


def funds_on(params: dict) -> list[str]:
    c = caps()
    if not c:
        return []
    out = []
    for sym in TESTED_SYMBOLS:
        try:
            if sym in c["symbols"] and STRATEGY in params_mod.resolve(params, sym)["strategies"]:
                out.append(sym)
        except Exception:  # noqa: BLE001  a symbol missing from the settings is simply off
            continue
    return out


def trend_ok(closes: list[float], price: float) -> bool:
    """The tested up-trend check (research/swing_trend_test.py): price above the 100-day average that includes today's
    15:55 price, and that average above the 100-day average of 20 sessions earlier. ``closes``: earlier sessions only."""
    if len(closes) < HISTORY_SESSIONS or not price:
        return False
    sma = (sum(closes[-99:]) + price) / 100
    sma_prev = sum(closes[-120:-20]) / 100
    return price > sma and sma > sma_prev


def trend_levels(closes: list[float], price: float) -> dict:
    """For the evening log only (Dec 29 2026): the numbers trend_ok compares, so each night's decision can be checked."""
    if len(closes) < HISTORY_SESSIONS or not price:
        return {}
    return {"price": round(price, 4), "sma100": round((sum(closes[-99:]) + price) / 100, 4),
            "sma100_20_sessions_before": round(sum(closes[-120:-20]) / 100, 4)}


def daily_closes(broker, syms: list[str], day: str) -> dict[str, list[float]]:
    """Split- and dividend-adjusted daily closes before ``day`` (the test used adjusted prices)."""
    end = datetime.fromisoformat(f"{day}T00:00:00").replace(tzinfo=ET).astimezone(timezone.utc)
    start = end - timedelta(days=260)
    try:
        bars = broker.bars(syms, start, end, timeframe="1Day", adjustment="all")
    except TypeError:  # a broker without the adjustment option
        bars = broker.bars(syms, start, end, timeframe="1Day")
    out: dict[str, list[float]] = {s: [] for s in syms}
    for b in sorted(bars, key=lambda b: b.ts):
        if b.symbol in out and b.ts.astimezone(ET).date().isoformat() < day:
            out[b.symbol].append(float(b.close))
    return out


# -- holdings file (shared with the premarket run) ------------------------------------------------------------------

def read_holdings(files) -> dict:
    try:
        return json.loads(files.read(HOLDINGS) or "{}")
    except Exception:  # noqa: BLE001
        return {}


def write_holdings(files, h: dict) -> None:
    files.write(HOLDINGS, json.dumps(h, indent=1, sort_keys=True), "Overnight holdings")


def unsold(files) -> set[str]:
    return {s for s, x in read_holdings(files).items() if not x.get("sold")}


def _ledger(files, day: str) -> list:
    try:
        return json.loads(files.read(f"data/overnight/{day}.json") or "[]")
    except Exception:  # noqa: BLE001
        return []


def _write_ledger(files, day: str, recs: list) -> None:
    files.write(f"data/overnight/{day}.json", json.dumps(recs, indent=1, default=str), f"Overnight hold, {day}")


def _submit(broker, sym: str, side: str, qty: int, cid: str, tif: str = "day") -> str:
    try:
        return broker.submit_market(sym, side, qty, cid, time_in_force=tif)
    except Exception as e:  # noqa: BLE001  a repeat after a minute that failed to save: take the earlier order
        if "client_order_id" in str(e) or "unique" in str(e).lower():
            got = broker.order_id_by_client_id(cid)
            if got:
                return got
        raise


def _alert(state: dict, msg: str, log) -> None:
    state.setdefault("alerts", []).append(msg)
    log(state, msg)


# -- evening: the 15:55 buy -----------------------------------------------------------------------------------------

def evening(broker, state: dict, engine, files, day: str, now: datetime, paused, log, day_bars=None) -> None:
    o = state.setdefault("overnight", {})
    if o.get("done_day") == day:
        return
    t = now.astimezone(ET).time()
    if t < BUY_FROM:
        return
    funds = funds_on(engine.params)
    if not funds:
        return
    handled = o.setdefault("handled", {}) if o.get("handled_day") == day else {}
    o["handled"], o["handled_day"] = handled, day

    def skip_all(why: str) -> None:
        for s in funds:
            handled.setdefault(s, {"skipped": why})
        o["done_day"] = day
        _write_ledger(files, day, _ledger(files, day) + [{"day": day, "symbol": s, "skipped": why} for s in funds])
        log(state, f"overnight hold: no buy tonight ({why})")

    if getattr(engine, "early_flatten", None) is not None:
        return skip_all("half day")
    g = engine.guard.state
    if g.halted or g.day_halted:
        return skip_all("stopped by the guardrails")
    if paused:
        return skip_all("manual pause")
    if files.read(STOP_FILE):
        return skip_all("waiting for a review (see the alert that stopped it)")
    late = t >= BUY_UNTIL
    c = sizing_caps(engine.params if hasattr(engine, "params") else {}, funds, state.get("sizing_equity"))
    if o.get("closes_day") != day:
        o["closes"] = daily_closes(broker, funds, day)
        o["closes_day"] = day
    prices = broker.latest_prices(funds)
    positions = broker.positions()
    spent = sum(x.get("qty", 0) * x.get("price_at_order", 0.0) for x in handled.values())
    for sym in funds:
        if sym in handled:
            continue
        busy = sym in engine.open_trades or sym in engine.pending or positions.get(sym, 0)
        if busy and not late:
            continue  # the day's own trade in this ETF is still closing; try again next minute
        if busy:
            handled[sym] = {"skipped": "a day trade in this ETF was still open at 15:58"}
            continue
        if late:
            handled[sym] = {"skipped": "not bought by 15:58"}
            continue
        p = float(prices.get(sym) or 0.0)
        p55 = _bar_open(day_bars or [], sym, day, BUY_FROM) or p   # the test judged the trend on the 15:55 open
        closes = o["closes"].get(sym, [])
        if len(closes) < HISTORY_SESSIONS or not p:
            handled[sym] = {"skipped": f"not enough daily history ({len(closes)} sessions)"}
            continue
        lv = trend_levels(closes, p55)
        log(state, f"overnight hold: {sym} trend check: price {lv['price']:.2f}, 100-day average {lv['sma100']:.2f}, "
                   f"the same average 20 sessions before {lv['sma100_20_sessions_before']:.2f}")
        if not trend_ok(closes, p55):
            handled[sym] = {"skipped": "no up-trend", "trend": lv}
            continue
        qty = int(min(c["per_fund"].get(sym, c["per"]), c["total"] - spent) // p)
        if qty <= 0:
            handled[sym] = {"skipped": "over the overnight cap"}
            continue
        oid = _submit(broker, sym, "buy", qty, f"ta-on-buy-{day}-{sym}")
        handled[sym] = {"qty": qty, "order": oid, "price_at_order": p}
        spent += qty * p
        log(state, f"overnight hold: bought {qty} {sym} at about {p:.2f} (order sent)")
    if all(s in handled for s in funds):
        o["done_day"] = day


def settle_evening(broker, state: dict, files, day: str, day_bars: list, log) -> dict[str, int]:
    """After the close: record tonight's buys and write the holdings file. Returns symbol -> shares expected overnight."""
    o = state.get("overnight") or {}
    holdings = {s: x for s, x in read_holdings(files).items() if not x.get("sold")}
    for sym, x in holdings.items():
        if x.get("buy_day", "") < day:
            _alert(state, f"ALERT: overnight hold: {sym} {x.get('qty')} shares bought {x.get('buy_day')} were NOT sold "
                          f"today ({x.get('sell_error') or x.get('sell_kind') or 'no sale filled'}); check Alpaca", log)
    if o.get("handled_day") != day:
        return {s: x["qty"] for s, x in holdings.items()}
    recs = _ledger(files, day)
    for sym, h in (o.get("handled") or {}).items():
        if "order" not in h:
            if not any(r.get("symbol") == sym and r.get("skipped") for r in recs):
                recs.append({"day": day, "symbol": sym, "skipped": h.get("skipped")})
            continue
        try:
            st = broker.order(h["order"])
        except Exception as e:  # noqa: BLE001
            _alert(state, f"ALERT: overnight hold: could not read the {sym} buy ({type(e).__name__}); check Alpaca", log)
            continue
        if not st.filled_qty:
            recs.append({"day": day, "symbol": sym, "skipped": f"buy not filled ({st.status})"})
            continue
        test = _bar_open(day_bars, sym, day, time(15, 55))
        holdings[sym] = {"buy_day": day, "qty": st.filled_qty, "buy_fill": st.filled_avg_price, "buy_order": h["order"],
                         "test_buy": test, "price_at_order": h.get("price_at_order"), "sold": False}
        recs.append({"day": day, "symbol": sym, "qty": st.filled_qty, "buy_fill": st.filled_avg_price, "test_buy": test})
    _write_ledger(files, day, recs)
    write_holdings(files, holdings)
    return {s: x["qty"] for s, x in holdings.items() if not x.get("sold")}


def _bar_open(bars, sym: str, day: str, at: time) -> float | None:
    for b in sorted((b for b in bars if b.symbol == sym), key=lambda b: b.ts):
        et = b.ts.astimezone(ET)
        if et.date().isoformat() == day and et.time() >= at:
            return float(b.open)
    return None


# -- morning: the sale at the open ----------------------------------------------------------------------------------

def place_open_sales(broker, files, day: str) -> list[str]:
    """Premarket run: a sale at the opening auction for each fund held overnight. Never buys, and never sells more
    than Alpaca shows held."""
    h = read_holdings(files)
    todo = [s for s, x in h.items() if not (x.get("sold") or x.get("sell_order") or x.get("buy_day", "") >= day)]
    if not todo:
        return []
    from . import actions as action_ledger
    sink: dict = {}
    broker = action_ledger.wrap(broker, sink, "premarket")
    positions = broker.positions()
    last = prior_closes(broker, sorted(todo), day)   # for the night's result (the day stop may leave it out)
    sent = []
    for sym in sorted(todo):
        x = h[sym]
        if last.get(sym):
            x["prior_close"], x["prior_close_day"] = last[sym], day
        qty = min(int(x["qty"]), int(positions.get(sym, 0)))
        if qty <= 0:
            x["sell_error"] = "Alpaca shows none held before the open"
            continue
        try:
            x["sell_order"] = _submit(broker, sym, "sell", qty, f"ta-on-sell-{day}-{sym}", "opg")
            x["sell_kind"] = "opening auction"
            sent.append(sym)
        except Exception as e:  # noqa: BLE001  the first minutes of the session sell it instead
            x["sell_error"] = f"{type(e).__name__}: {e}"[:200]
    write_holdings(files, h)
    if sink.get("actions"):
        files.write(f"data/actions/premarket-{day}.json", json.dumps(sink["actions"], indent=1, default=str),
                    f"Premarket orders, {day}")
    return sent


def morning(broker, state: dict, files, day: str, now: datetime, log) -> set[str]:
    """Each minute until every fund held overnight is sold. Returns the funds still held (day trades there wait)."""
    h = read_holdings(files)
    left = {s for s, x in h.items() if not x.get("sold") and x.get("buy_day", "") < day}
    if not left:
        return set()
    opened = datetime.fromisoformat(f"{day}T09:30:00").replace(tzinfo=ET).astimezone(timezone.utc)
    changed = False
    positions = broker.positions()
    for sym in sorted(left):
        x = h[sym]
        st = None
        if x.get("sell_order"):
            try:
                st = broker.order(x["sell_order"])
            except Exception:  # noqa: BLE001
                st = None
        if x.get("sell_order") and st is None:
            continue  # can't read the sale: never send a second one blind; try again next minute
        if positions.get(sym, 0) <= 0 or (st is not None and st.status == "filled"):
            fills = x.get("sale_fills", []) + ([[st.filled_qty, st.filled_avg_price]] if st and st.filled_qty else [])
            q = sum(f[0] for f in fills)
            avg = sum(f[0] * f[1] for f in fills) / q if q else None
            x.update({"sold": True, "sell_day": day, "sell_fill": round(avg, 4) if avg else None})
            changed = True
            _record_night(state, files, sym, x, log)
            continue
        if st is not None and st.status in ("new", "accepted", "pending_new", "partially_filled", "held") \
                and now < opened + SELL_WAIT:
            continue  # the auction sale is working
        if x.get("market_sell"):
            if st is None or st.status not in ("canceled", "expired", "rejected"):
                continue  # the market sale is working
            x["market_sell"] = False   # the market sale ended unfilled: sell again
            changed = True
        try:
            if x.get("sell_order") and st is not None and st.status not in ("filled", "canceled", "expired", "rejected"):
                broker.cancel(x["sell_order"])   # never two sales at once: the market sale waits for the cancel
                log(state, f"overnight hold: {sym} not sold at the auction; cancelling it to sell at market")
                continue
            if st is not None and st.filled_qty:
                x.setdefault("sale_fills", []).append([st.filled_qty, st.filled_avg_price])
            held = int(broker.positions().get(sym, 0))
            if held <= 0:
                continue  # sold meanwhile; recorded next minute
            x["sell_try"] = int(x.get("sell_try", 0)) + 1   # a new id each try: a resend must not adopt the dead order
            x["sell_order"] = _submit(broker, sym, "sell", held, f"ta-on-mkt-{day}-{sym}-{x['sell_try']}")
            x["market_sell"] = True
            x["sell_kind"] = "market order after the open"
            changed = True
            log(state, f"overnight hold: {sym} not sold at the auction; market sale sent")
        except Exception as e:  # noqa: BLE001  try again next minute
            log(state, f"overnight hold: could not sell {sym} yet ({type(e).__name__}: {e}); trying again")
    if changed:
        write_holdings(files, h)
    return {s for s, x in h.items() if not x.get("sold") and x.get("buy_day", "") < day}


def prior_closes(broker, syms: list[str], day: str) -> dict[str, float]:
    """Each fund's official close on the session before ``day`` (unadjusted daily bars): the price Alpaca's prior-close
    account value marks the shares at."""
    if not syms:
        return {}
    end = datetime.fromisoformat(f"{day}T00:00:00").replace(tzinfo=ET).astimezone(timezone.utc)
    try:
        bars = broker.bars(syms, end - timedelta(days=10), end, timeframe="1Day")
    except Exception:  # noqa: BLE001
        return {}
    out: dict[str, float] = {}
    for b in sorted(bars, key=lambda b: b.ts):
        if b.ts.astimezone(ET).date().isoformat() < day:
            out[b.symbol] = float(b.close)
    return out


def night_result(broker, files, day: str, now: datetime | None = None) -> float | None:
    """Last night's result for the overnight hold, in dollars: each fund from the prior session's close to its sale
    fill, or, while still held, to its price at the open (frozen then, so nothing after the open is left out of the
    day stop). None when nothing was held overnight."""
    h = read_holdings(files)
    held = {s: x for s, x in h.items() if x.get("buy_day", "") < day and (not x.get("sold") or x.get("sell_day") == day)}
    if not held:
        return None
    changed = False
    need = [s for s, x in held.items() if x.get("prior_close") is None or x.get("prior_close_day") != day]
    if need:
        pc = prior_closes(broker, need, day)
        for s in need:
            held[s]["prior_close"] = pc.get(s) or held[s].get("buy_fill")
            held[s]["prior_close_day"] = day
            changed = True
    opened = datetime.fromisoformat(f"{day}T09:30:00").replace(tzinfo=ET).astimezone(timezone.utc)
    unmarked = [s for s, x in held.items() if not x.get("sold") and x.get("open_mark_day") != day]
    if unmarked and (now is None or now >= opened):
        prices = broker.latest_prices(unmarked)
        for s in unmarked:
            if prices.get(s):
                held[s]["open_mark"], held[s]["open_mark_day"] = float(prices[s]), day
                changed = True
    total = 0.0
    for s, x in held.items():
        px = x.get("sell_fill") if x.get("sold") else (x.get("open_mark") if x.get("open_mark_day") == day else None)
        if px and x.get("prior_close"):
            total += (float(px) - float(x["prior_close"])) * int(x.get("qty") or 0)
    if changed:
        write_holdings(files, h)
    return round(total, 2)


def _record_night(state: dict, files, sym: str, x: dict, log) -> None:
    qty, bf, sf = int(x.get("qty") or 0), x.get("buy_fill"), x.get("sell_fill")
    net = round((sf - bf) * qty, 2) if bf and sf else None
    rec = {"symbol": sym, "buy_day": x.get("buy_day"), "sell_day": x.get("sell_day"), "qty": qty, "buy_fill": bf,
           "sell_fill": sf, "test_buy": x.get("test_buy"), "net_before_fees": net, "sell_kind": x.get("sell_kind")}
    recs = _ledger(files, x["buy_day"])
    recs.append({**rec, "night": "closed"})
    _write_ledger(files, x["buy_day"], recs)
    try:
        fills = json.loads(files.read(FILLS) or "[]")
    except Exception:  # noqa: BLE001
        fills = []
    rec["held_usd"] = round((bf or 0.0) * qty, 2)
    fills.append(rec)
    files.write(FILLS, json.dumps(fills, indent=1, default=str), "Overnight fills")
    night = [r for r in fills if r.get("sell_day") == x.get("sell_day") and r.get("buy_day") == x.get("buy_day")]
    loss = sum(r.get("net_before_fees") or 0.0 for r in night)
    held = sum(r.get("held_usd") or 0.0 for r in night)
    if held and loss < -REVIEW_NIGHT_SHARE * held and not files.read(STOP_FILE):
        _alert(state, f"ALERT: overnight hold: the night to {x.get('sell_day')} lost ${-loss:,.0f} "
                      f"({-loss / held:.1%} of ${held:,.0f} held); buys stop until a review", log)
        stop(files, f"the night to {x.get('sell_day')} lost ${-loss:,.0f} ({-loss / held:.1%} of what was held)")


def stop(files, why: str) -> None:
    files.write(STOP_FILE, json.dumps({"why": why, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}),
                "Overnight hold stopped for a review")


def fill_check(files, day_bars: list, day: str) -> dict:
    """After the close: add the test's sale price (the 9:30 bar's open) to nights sold today, and compare fills with the
    test over the recent nights. Returns {"nights", "avg_worse", "alert"}."""
    try:
        fills = json.loads(files.read(FILLS) or "[]")
    except Exception:  # noqa: BLE001
        return {"nights": 0, "avg_worse": None, "alert": None}
    changed = False
    for r in fills:
        if r.get("sell_day") == day and r.get("test_sell") is None:
            r["test_sell"] = _bar_open(day_bars, r["symbol"], day, time(9, 30))
            changed = True
    if changed:
        files.write(FILLS, json.dumps(fills, indent=1, default=str), "Overnight fills")
    worse = []
    for r in fills[-30:]:
        if r.get("buy_fill") and r.get("test_buy") and r.get("sell_fill") and r.get("test_sell"):
            worse.append((r["buy_fill"] - r["test_buy"]) / r["test_buy"] + (r["test_sell"] - r["sell_fill"]) / r["test_sell"])
    avg = sum(worse) / len(worse) if worse else None
    alert = None
    if avg is not None and len(worse) >= FILL_MIN_NIGHTS and avg > FILL_TRIGGER and not files.read(STOP_FILE):
        alert = (f"ALERT: overnight hold fills average {avg:.4%} worse than the test over {len(worse)} nights "
                 f"(review trigger {FILL_TRIGGER:.3%}); buys stop until a review")
        stop(files, alert)
    return {"nights": len(worse), "avg_worse": avg, "alert": alert}
