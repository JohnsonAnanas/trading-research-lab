"""Point-in-time feature calculators on synthetic series (Step 50, stdlib only).

Each function reads only points **visible at ``asof_date``** (``known_at`` on/before
it), excludes the current bar where appropriate, raises a clear exception on
insufficient history, and is fully deterministic. **No real data, no network, no
pandas.** ``lookback_days``/``window_days`` count series points (synthetic series
are daily-consecutive).
"""
from __future__ import annotations

import math
import statistics
from typing import Dict

from .time_series import SyntheticTimeSeries, asof_points

#: Whether each calculator must EXCLUDE the asof (current) bar from its window.
#: Returns/changes legitimately use the current bar as an endpoint (it is known
#: at asof); averages/zscore exclude it (no peeking at the bar being decided).
CURRENT_BAR_POLICY: Dict[str, bool] = {
    "simple_return": False,
    "log_return": False,
    "simple_moving_average": True,
    "price_above_sma": True,
    "change_over_window": False,
    "spread": False,
    "ratio": False,
    "zscore": True,
    "realized_volatility": False,
}


class CalculatorError(Exception):
    """Base class for calculator errors."""


class InsufficientHistoryError(CalculatorError):
    """Not enough visible history to compute the requested window."""


def _visible(series: SyntheticTimeSeries, asof_date: str):
    pts = asof_points(series, asof_date)
    if not pts:
        raise InsufficientHistoryError(
            f"{series.series_id}: no points visible at asof {asof_date}"
        )
    return pts


def _require(n_have: int, n_need: int, what: str) -> None:
    if n_have < n_need:
        raise InsufficientHistoryError(
            f"{what}: need {n_need} visible points, have {n_have}"
        )


# --------------------------------------------------------------------------- #
# returns / changes (use current bar as endpoint)
# --------------------------------------------------------------------------- #
def simple_return(series, asof_date: str, lookback_days: int) -> float:
    pts = _visible(series, asof_date)
    _require(len(pts), lookback_days + 1, f"simple_return[{series.series_id}]")
    cur, past = pts[-1].value, pts[-1 - lookback_days].value
    if past == 0:
        raise CalculatorError(f"{series.series_id}: division by zero (past value 0)")
    return cur / past - 1.0


def log_return(series, asof_date: str, lookback_days: int) -> float:
    pts = _visible(series, asof_date)
    _require(len(pts), lookback_days + 1, f"log_return[{series.series_id}]")
    cur, past = pts[-1].value, pts[-1 - lookback_days].value
    if cur <= 0 or past <= 0:
        raise CalculatorError(f"{series.series_id}: log_return needs positive values")
    return math.log(cur / past)


def change_over_window(series, asof_date: str, lookback_days: int) -> float:
    pts = _visible(series, asof_date)
    _require(len(pts), lookback_days + 1, f"change_over_window[{series.series_id}]")
    return pts[-1].value - pts[-1 - lookback_days].value


# --------------------------------------------------------------------------- #
# moving average / trend (exclude current bar)
# --------------------------------------------------------------------------- #
def simple_moving_average(series, asof_date: str, window_days: int) -> float:
    pts = _visible(series, asof_date)
    _require(len(pts), window_days + 1, f"simple_moving_average[{series.series_id}]")
    window = pts[-1 - window_days:-1]  # current bar excluded
    return statistics.fmean(p.value for p in window)


def price_above_sma(series, asof_date: str, window_days: int) -> bool:
    pts = _visible(series, asof_date)
    sma = simple_moving_average(series, asof_date, window_days)
    return pts[-1].value > sma


# --------------------------------------------------------------------------- #
# cross-series
# --------------------------------------------------------------------------- #
def _latest_value(series, asof_date: str) -> float:
    return _visible(series, asof_date)[-1].value


def spread(series_a, series_b, asof_date: str) -> float:
    return _latest_value(series_a, asof_date) - _latest_value(series_b, asof_date)


def ratio(series_a, series_b, asof_date: str) -> float:
    b = _latest_value(series_b, asof_date)
    if b == 0:
        raise CalculatorError("ratio: division by zero (series_b latest is 0)")
    return _latest_value(series_a, asof_date) / b


# --------------------------------------------------------------------------- #
# standardization / volatility
# --------------------------------------------------------------------------- #
def zscore(series, asof_date: str, window_days: int) -> float:
    pts = _visible(series, asof_date)
    _require(len(pts), window_days + 1, f"zscore[{series.series_id}]")
    window = [p.value for p in pts[-1 - window_days:-1]]  # current bar excluded
    mean = statistics.fmean(window)
    sd = statistics.pstdev(window)
    if sd == 0:
        raise CalculatorError(f"{series.series_id}: zscore undefined (zero stdev)")
    return (pts[-1].value - mean) / sd


def realized_volatility(series, asof_date: str, window_days: int) -> float:
    """Annualized stdev of the last ``window_days`` daily log returns."""
    pts = _visible(series, asof_date)
    _require(len(pts), window_days + 1, f"realized_volatility[{series.series_id}]")
    tail = pts[-(window_days + 1):]
    rets = []
    for prev, cur in zip(tail[:-1], tail[1:]):
        if prev.value <= 0 or cur.value <= 0:
            raise CalculatorError(f"{series.series_id}: realized_volatility needs positive values")
        rets.append(math.log(cur.value / prev.value))
    return statistics.pstdev(rets) * math.sqrt(252)


# --------------------------------------------------------------------------- #
# metadata (for the no-lookahead harness)
# --------------------------------------------------------------------------- #
def describe_calculator(name: str, *, excludes_current_bar: bool = None) -> dict:
    """Describe a calculator's current-bar policy. ``excludes_current_bar`` lets a
    caller (e.g. a test) assert what an implementation actually did."""
    if name not in CURRENT_BAR_POLICY:
        raise CalculatorError(f"unknown calculator: {name!r}")
    should = CURRENT_BAR_POLICY[name]
    return {
        "calculator": name,
        "should_exclude_current_bar": should,
        "excludes_current_bar": should if excludes_current_bar is None else excludes_current_bar,
    }
