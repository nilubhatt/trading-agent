"""Small streaming indicators. Pure Python so the live Lambda needs no heavy packages."""

from __future__ import annotations

from collections import deque


class RollingATR:
    """Average true range over the last ``period`` bars (simple average)."""

    def __init__(self, period: int):
        self.period = period
        self._trs: deque[float] = deque(maxlen=period)
        self._prev_close: float | None = None

    def update(self, high: float, low: float, close: float) -> None:
        if self._prev_close is None:
            tr = high - low
        else:
            tr = max(high - low, abs(high - self._prev_close), abs(low - self._prev_close))
        self._trs.append(tr)
        self._prev_close = close

    @property
    def ready(self) -> bool:
        return len(self._trs) == self.period

    @property
    def value(self) -> float:
        return sum(self._trs) / len(self._trs) if self._trs else 0.0


class SessionVWAP:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._pv = 0.0
        self._v = 0.0

    def update(self, high: float, low: float, close: float, volume: float) -> None:
        typical = (high + low + close) / 3
        self._pv += typical * volume
        self._v += volume

    @property
    def value(self) -> float | None:
        return self._pv / self._v if self._v > 0 else None
