"""Action ledger: every order the system sends, changes, cancels or closes, with the broker's answer.

The runner wraps the broker in ``ActionRecorder`` so each state-changing call is written down,
success or error, before anything else happens. The reconciler later compares this ledger with
Alpaca's own records. Reads (clock, account, bars, order status) are not recorded.

The ledger lives in the runner state during the day and is written to data/actions/<day>.json
at the end of the day.
"""

from __future__ import annotations

from datetime import datetime, timezone

RECORDED = ("submit_entry", "submit_market", "replace_stop", "cancel", "close_position")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class ActionRecorder:
    """Wraps a broker. State-changing calls are recorded in ``sink`` (a list); others pass through."""

    def __init__(self, broker, sink: list, source: str = "runner"):
        self._broker = broker
        self._sink = sink
        self.source = source

    def __getattr__(self, name):
        attr = getattr(self._broker, name)
        if name not in RECORDED or not callable(attr):
            return attr

        def recorded(*args, **kwargs):
            rec = {"ts": _now(), "action": name, "source": self.source, **_describe(name, args, kwargs)}
            try:
                result = attr(*args, **kwargs)
            except Exception as e:  # noqa: BLE001  recorded, then raised as before
                rec["error"] = f"{type(e).__name__}: {e}"[:400]
                self._sink.append(rec)
                raise
            if isinstance(result, str):
                rec["result_id"] = result
            self._sink.append(rec)
            return result

        return recorded


def _describe(name: str, args: tuple, kwargs: dict) -> dict:
    a = list(args)
    if name == "submit_entry":
        keys = ("symbol", "side", "qty", "stop_price", "client_id")
        d = dict(zip(keys, a))
        d.update({k: v for k, v in kwargs.items() if k in keys})
        side = d.get("side")
        d["side"] = getattr(side, "value", side)
        return d
    if name == "submit_market":   # the overnight hold's buy at 15:55 and sale at the open
        keys = ("symbol", "side", "qty", "client_id", "time_in_force")
        d = dict(zip(keys, a))
        d.update({k: v for k, v in kwargs.items() if k in keys})
        return d
    if name == "replace_stop":
        d = dict(zip(("order_id", "stop_price"), a))
        d.update(kwargs)
        return d
    if name == "cancel":
        return {"order_id": a[0] if a else kwargs.get("order_id")}
    if name == "close_position":
        return {"symbol": a[0] if a else kwargs.get("symbol")}
    return {}


def wrap(broker, state: dict, source: str = "runner"):
    """Record into ``state['actions']``. Safe to call on an already wrapped broker."""
    if isinstance(broker, ActionRecorder):
        broker = broker._broker
    return ActionRecorder(broker, state.setdefault("actions", []), source)
