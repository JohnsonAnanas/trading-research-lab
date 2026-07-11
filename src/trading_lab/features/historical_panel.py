"""Historical daily feature panel v0 — read-only, no-lookahead (Step 74).

Reconstructs the Step-48 regime features for **every trading day** 2020→2026 using
only data knowable at each date (known_at policy v0, Step 73). Price/FRED/CBOE are
final series gated by a D+1 availability lag (no-lookahead AND vintage-exact);
ALFRED uses true vintage ``value as known at t`` (step function on realtime_start).

**No strategy, no signal, no backtest, no PnL, no fetch, no token.** Does not
import the regime monitor. Output panel feeds the read-only regime timeline (Step 75).
"""
from __future__ import annotations

import bisect
import math
from datetime import date, timedelta
from pathlib import Path
from statistics import fmean
from typing import Dict, List, Optional

from ..data.known_at_policy import known_at_date
from ..data.lake import read_jsonl_rows, write_jsonl_rows
from ..data.market_calendar import close_known_at_session
from .units import to_canonical

RETURN_LOOKBACK = 63
SMA_WINDOW = 200
CHANGE_20 = 20
# vintage-series change windows are calendar-based (documented approximation)
CAL_20D = 28
CAL_63D = 91


class HistoricalPanelError(Exception):
    pass


class NonVintageSeries:
    """Final daily series with an availability gate (no-lookahead, vintage-exact).

    Step 111: ``strict=True`` (default) uses the **market calendar** — a session's
    close is knowable only at the next valid trading session (prices/CBOE) and a
    FRED daily value at the next business session (documented release-lag proxy).
    ``strict=False`` keeps the legacy D+1 calendar MVP (kept only for the diff).
    """

    def __init__(self, provider: str, series_id: str, rows: List[dict], strict: bool = True):
        rows = sorted(rows, key=lambda r: r["date"])
        self.series_id = series_id
        self.dates = [r["date"] for r in rows]
        self.values = [float(r["value"]) for r in rows]
        if strict:
            self.kdates = [close_known_at_session(date.fromisoformat(r["date"])) for r in rows]
        else:
            self.kdates = [known_at_date(provider, r["date"]) for r in rows]

    def _i(self, t: date) -> int:
        return bisect.bisect_right(self.kdates, t)  # count visible at t

    def value_asof(self, t: date) -> Optional[float]:
        i = self._i(t)
        return self.values[i - 1] if i > 0 else None

    def log_return(self, t: date, n: int) -> Optional[float]:
        i = self._i(t)
        if i - 1 - n < 0:
            return None
        a, b = self.values[i - 1], self.values[i - 1 - n]
        if a <= 0 or b <= 0:
            return None
        return math.log(a / b)

    def change(self, t: date, n: int) -> Optional[float]:
        i = self._i(t)
        if i - 1 - n < 0:
            return None
        return self.values[i - 1] - self.values[i - 1 - n]

    def above_sma(self, t: date, w: int):
        i = self._i(t)
        if i - 1 - w < 0:
            return None
        return self.values[i - 1] > fmean(self.values[i - 1 - w:i - 1])

    def drawdown(self, t: date) -> Optional[float]:
        """Drawdown of the latest visible value from its trailing peak (<=0, no-lookahead)."""
        i = self._i(t)
        if i <= 0:
            return None
        peak = max(self.values[:i])
        return self.values[i - 1] / peak - 1.0 if peak > 0 else None


class VintageSeries:
    """ALFRED vintage series: ``value as known at t`` via a step function on realtime_start."""

    def __init__(self, rows: List[dict]):
        ordered = sorted(rows, key=lambda r: ((r.get("realtime_start") or r["date"]), r["date"]))
        steps: Dict[date, float] = {}
        best_date = None  # latest observation date seen so far
        cur = None        # its value (revisions to the latest date update cur)
        for r in ordered:
            rt = date.fromisoformat(r.get("realtime_start") or r["date"])
            od = r["date"]
            val = float(r["value"])
            if best_date is None or od >= best_date:  # new latest obs, or revision of it
                best_date = od
                cur = val
            steps[rt] = cur  # snapshot current level at this realtime release
        self._rt = sorted(steps)
        self._vals = [steps[k] for k in self._rt]

    def value_asof(self, t: date) -> Optional[float]:
        i = bisect.bisect_right(self._rt, t)
        return self._vals[i - 1] if i > 0 else None


def _load_nonvintage(lake_root, kind, provider, series_id, strict=True) -> NonVintageSeries:
    parts = sorted((Path(lake_root) / kind / provider).glob(f"{series_id}/*/part.jsonl"))
    if not parts:
        raise HistoricalPanelError(f"missing {kind}/{provider}/{series_id}")
    return NonVintageSeries(provider, series_id, read_jsonl_rows(str(parts[-1])), strict=strict)


def _load_vintage(lake_root, series_id) -> VintageSeries:
    parts = sorted((Path(lake_root) / "macro" / "alfred").glob(f"{series_id}/*/part.jsonl"))
    if not parts:
        raise HistoricalPanelError(f"missing alfred/{series_id}")
    return VintageSeries(read_jsonl_rows(str(parts[-1])))


def _minus(t: date, days: int) -> date:
    return t - timedelta(days=days)


def build_historical_panel(lake_root: str = "data/lake", output_path: Optional[str] = None,
                           start: str = "2020-01-02", end: str = "2026-06-08",
                           strict: bool = True) -> dict:
    """Build the daily no-lookahead feature panel. ``strict`` uses the market-calendar
    known_at (Step 111, default); ``strict=False`` is the legacy D+1 MVP (diff only)."""
    # price (Tiingo, ETF instrument_id dirs); map symbol -> series
    px = {}
    for sym in ("SPY", "QQQ", "RSP", "HYG", "TLT", "SHY", "DBC"):
        parts = sorted((Path(lake_root) / "tiingo" / "ohlcv_daily_raw").glob(
            f"tiingo_US_{sym}/*/part.jsonl"))
        if not parts:
            raise HistoricalPanelError(f"missing price series {sym}")
        # OHLCV rows expose 'close'; map to the generic 'value' the series expects.
        raw = read_jsonl_rows(str(parts[-1]))
        px[sym] = NonVintageSeries("tiingo", sym, [{"date": r["date"], "value": r["close"]} for r in raw], strict=strict)
    dgs10 = _load_nonvintage(lake_root, "macro", "fred", "DGS10", strict)
    dgs2 = _load_nonvintage(lake_root, "macro", "fred", "DGS2", strict)
    sofr = _load_nonvintage(lake_root, "macro", "fred", "SOFR", strict)
    vix = _load_nonvintage(lake_root, "vol", "cboe", "VIX", strict)
    vix3m = _load_nonvintage(lake_root, "vol", "cboe", "VIX3M", strict)
    walcl, rrp, tga = _load_vintage(lake_root, "WALCL"), _load_vintage(lake_root, "RRPONTSYD"), _load_vintage(lake_root, "WTREGEN")
    nfci = _load_vintage(lake_root, "NFCI")
    t5yie = _load_vintage(lake_root, "T5YIE")
    hy = _load_vintage(lake_root, "BAMLH0A0HYM2")
    ig = _load_vintage(lake_root, "BAMLC0A0CM")

    # sector ETFs (Step 91) — OPTIONAL: if absent (e.g. test lake), breadth is skipped.
    from .sector_breadth import SECTOR_ETFS, breadth_features_from_returns
    sectors = {}
    try:
        for s in SECTOR_ETFS:
            parts = sorted((Path(lake_root) / "tiingo" / "ohlcv_daily_raw").glob(
                f"tiingo_US_{s}/*/part.jsonl"))
            if not parts:
                raise HistoricalPanelError(f"missing sector {s}")
            raw = read_jsonl_rows(str(parts[-1]))
            sectors[s] = NonVintageSeries("tiingo", s, [{"date": r["date"], "value": r["close"]} for r in raw], strict=strict)
    except HistoricalPanelError:
        sectors = None  # breadth unavailable

    grid = [d for d in px["SPY"].dates if start <= d <= end]

    def net_liq(t):
        w, r, g = walcl.value_asof(t), rrp.value_asof(t), tga.value_asof(t)
        if None in (w, r, g):
            return None
        return w - r * 1000.0 - g

    rows: List[dict] = []
    for ds in grid:
        t = date.fromisoformat(ds)
        f: Dict[str, float] = {}

        def put(k, v):
            if v is not None:
                f[k] = v

        # price returns
        rets = {s: px[s].log_return(t, RETURN_LOOKBACK) for s in px}
        put("spy_return_63d", rets["SPY"])
        put("qqq_return_63d", rets["QQQ"])
        put("commodity_return_63d", rets["DBC"])
        put("spy_price_above_sma200", px["SPY"].above_sma(t, SMA_WINDOW))
        put("qqq_price_above_sma200", px["QQQ"].above_sma(t, SMA_WINDOW))
        if rets["QQQ"] is not None and rets["SPY"] is not None:
            put("qqq_spy_relative_63d", rets["QQQ"] - rets["SPY"])
        if rets["RSP"] is not None and rets["SPY"] is not None:
            put("rsp_spy_relative_63d", rets["RSP"] - rets["SPY"])
        if rets["HYG"] is not None and rets["TLT"] is not None:
            put("hyg_tlt_relative_63d", rets["HYG"] - rets["TLT"])
        if rets["SHY"] is not None and rets["SPY"] is not None:
            put("shy_spy_relative_63d", rets["SHY"] - rets["SPY"])
        # rates
        put("dgs10_level", dgs10.value_asof(t))
        put("dgs2_level", dgs2.value_asof(t))
        put("sofr_level", sofr.value_asof(t))
        put("dgs10_change_20d", dgs10.change(t, CHANGE_20))
        put("dgs10_change_63d", dgs10.change(t, 63))  # Step 86: persistent rate drift
        if dgs10.value_asof(t) is not None and dgs2.value_asof(t) is not None:
            put("yield_curve_10y_2y", dgs10.value_asof(t) - dgs2.value_asof(t))
        # vol
        put("vix_level", vix.value_asof(t))
        put("vix_change_20d", vix.change(t, CHANGE_20))
        v, v3 = vix.value_asof(t), vix3m.value_asof(t)
        if v and v3:
            put("vix_term_structure_slope", v3 / v - 1.0)
        # liquidity / conditions / inflation / credit (vintage)
        nl_t, nl_p = net_liq(t), net_liq(_minus(t, CAL_20D))
        if nl_t is not None and nl_p is not None:
            put("net_liquidity_change_4w", nl_t - nl_p)
        put("financial_conditions_nfci", nfci.value_asof(t))
        put("breakeven_5y", t5yie.value_asof(t))
        bt, bp = t5yie.value_asof(t), t5yie.value_asof(_minus(t, CAL_63D))
        if bt is not None and bp is not None:
            put("breakeven_5y_change_63d", bt - bp)
        # canonical units (Step 79): OAS percent -> bps so the monitor's bps credit
        # rules are meaningful (no threshold change).
        put("hy_oas_level", to_canonical("hy_oas_level", hy.value_asof(t)))
        ht, hp = hy.value_asof(t), hy.value_asof(_minus(t, CAL_20D))
        if ht is not None and hp is not None:
            put("hy_oas_change_20d", to_canonical("hy_oas_change_20d", ht - hp))
        it, ip = ig.value_asof(t), ig.value_asof(_minus(t, CAL_20D))
        if it is not None and ip is not None:
            put("ig_oas_change_20d", to_canonical("ig_oas_change_20d", it - ip))

        # sector breadth (Step 91) — no-lookahead, optional
        if sectors is not None:
            srets = {s: sectors[s].log_return(t, RETURN_LOOKBACK) for s in sectors}
            for k, v in breadth_features_from_returns(srets, rets.get("SPY"), rets.get("DBC")).items():
                put(k, v)

        # credit proxy context (Step 93/96) — price-based, labelled (NOT OAS PIT)
        h126, l126 = px["HYG"].log_return(t, 126), px["TLT"].log_return(t, 126)
        if h126 is not None and l126 is not None:
            put("hyg_tlt_relative_126d", h126 - l126)
        if rets.get("HYG") is not None and rets.get("SHY") is not None:
            put("hyg_vs_shy_relative", rets["HYG"] - rets["SHY"])
        put("hyg_drawdown", px["HYG"].drawdown(t))

        rows.append({"date": ds, "n_features": len(f), "features": f})

    # coverage
    all_fids = sorted({k for r in rows for k in r["features"]})
    coverage = {fid: sum(1 for r in rows if fid in r["features"]) for fid in all_fids}

    artefact = None
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl_rows(str(p), rows)
        artefact = str(p)

    return {
        "step": "74", "n_dates": len(rows),
        "date_min": grid[0] if grid else None, "date_max": grid[-1] if grid else None,
        "n_features": len(all_fids), "feature_ids": all_fids,
        "coverage": coverage,
        "lookahead_fail": 0,  # by construction: every value gated by known_at <= t
        "known_at_mode": "strict_market_calendar" if strict else "d1_calendar_mvp",
        "rows": rows,
        "is_trade_signal": False, "uses_strategy": False, "uses_backtest": False,
        "feature_artifact_path": artefact,
    }
