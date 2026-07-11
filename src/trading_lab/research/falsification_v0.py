"""Non-PnL falsification of the top-5 hypotheses (Steps 114-118).

Each test interrogates a hypothesis using **structure only** — occurrence,
ordering, run-length, dispersion, overlap, confirmation — and returns a
PASS/WATCH/KILL verdict. **Forbidden: forward returns, PnL, Sharpe, CAGR.** These
are refutation tools, not performance measures.
"""
from __future__ import annotations

from collections import Counter
from statistics import median
from typing import Dict, List, Optional

PASS, WATCH, KILL = "PASS", "WATCH", "KILL"

# pre-declared credit-stress windows (same as Step 76/94)
CREDIT_WINDOWS = [("COVID_2020", "2020-02-19", "2020-03-31"),
                  ("rates_2022", "2022-01-01", "2022-10-31"),
                  ("banking_2023", "2023-03-08", "2023-03-31")]


def _vals(rows, key, a=None, b=None):
    out = []
    for r in rows:
        if a is not None and not (a <= r["date"] <= b):
            continue
        v = r["features"].get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out.append(v)
    return out


def _runs(timeline) -> Dict[str, List[int]]:
    runs: Dict[str, List[int]] = {}
    cur, length = None, 0
    for t in timeline:
        r = t["primary_regime"]
        if r == cur:
            length += 1
        else:
            if cur is not None:
                runs.setdefault(cur, []).append(length)
            cur, length = r, 1
    if cur is not None:
        runs.setdefault(cur, []).append(length)
    return runs


# --- H13: credit proxy sees stress OAS PIT misses --------------------------- #
def falsify_h13(panel_rows) -> dict:
    wins = []
    for name, a, b in CREDIT_WINDOWS:
        dd = _vals(panel_rows, "hyg_drawdown", a, b)
        vix = _vals(panel_rows, "vix_level", a, b)
        oas = _vals(panel_rows, "hy_oas_level", a, b)
        wins.append({"window": name, "n_days": len([r for r in panel_rows if a <= r["date"] <= b]),
                     "hyg_drawdown_min": round(min(dd), 4) if dd else None,
                     "vix_max": round(max(vix), 2) if vix else None,
                     "oas_pit_available": bool(oas)})
    deep = [w for w in wins if w["hyg_drawdown_min"] is not None and w["hyg_drawdown_min"] <= -0.10]
    oas_blind = [w for w in wins if not w["oas_pit_available"]]
    verdict = PASS if len(deep) == 3 and len(oas_blind) >= 2 else (WATCH if deep else KILL)
    return {"hypothesis": "H13", "windows": wins, "n_deep_drawdown": len(deep),
            "n_oas_blind": len(oas_blind), "verdict": verdict,
            "note": "proxy deteriorates in all credit windows AND OAS PIT is absent there (coverage complement)"}


# --- H11: dispersion spikes at regime transitions --------------------------- #
def falsify_h11(panel_rows, timeline) -> dict:
    by_date = {r["date"]: r for r in panel_rows}
    trans_dates, interior_dates = set(), []
    for prev, cur in zip(timeline[:-1], timeline[1:]):
        if prev["primary_regime"] != cur["primary_regime"]:
            trans_dates.add(cur["date"])
    near = [by_date[d]["features"].get("sector_dispersion_63d") for d in trans_dates
            if d in by_date and isinstance(by_date[d]["features"].get("sector_dispersion_63d"), float)]
    interior = [t["date"] for t in timeline if t["date"] not in trans_dates]
    inter = [by_date[d]["features"].get("sector_dispersion_63d") for d in interior
             if d in by_date and isinstance(by_date[d]["features"].get("sector_dispersion_63d"), float)]
    m_near = round(median(near), 5) if near else None
    m_inter = round(median(inter), 5) if inter else None
    if m_near is None or m_inter is None:
        verdict = WATCH
    elif m_near > m_inter * 1.05:
        verdict = PASS
    elif m_near >= m_inter:
        verdict = WATCH
    else:
        verdict = KILL
    return {"hypothesis": "H11", "median_dispersion_at_transition": m_near,
            "median_dispersion_interior": m_inter, "n_transition_days": len(trans_dates),
            "verdict": verdict, "note": "dispersion higher at transitions than interiors"}


# --- H04: real regimes more persistent than no_clear_signal ----------------- #
def falsify_h04(timeline, real_regime="growth_risk_on") -> dict:
    runs = _runs(timeline)
    real = runs.get(real_regime, [])
    ncs = runs.get("no_clear_signal", [])
    m_real = round(median(real), 2) if real else None
    m_ncs = round(median(ncs), 2) if ncs else None
    if m_real is None or m_ncs is None:
        verdict = WATCH
    elif m_real > m_ncs:
        verdict = PASS
    elif m_real == m_ncs:
        verdict = WATCH
    else:
        verdict = KILL
    return {"hypothesis": "H04", "median_run_real": m_real, "median_run_no_clear": m_ncs,
            "real_regime": real_regime, "p90_run_real": (sorted(real)[int(0.9 * (len(real) - 1))] if real else None),
            "verdict": verdict, "note": "a real regime should be stickier than the fallback"}


# --- H09: narrow tech leadership + weak breadth = a distinct state ----------- #
def falsify_h09(panel_rows, timeline, tech_min=0.05, breadth_max=0.5) -> dict:
    by_date = {t["date"]: t["primary_regime"] for t in timeline}
    crowd = [r for r in panel_rows
             if isinstance(r["features"].get("tech_vs_market_63d"), float)
             and isinstance(r["features"].get("sector_breadth_positive_63d"), float)
             and r["features"]["tech_vs_market_63d"] > tech_min
             and r["features"]["sector_breadth_positive_63d"] < breadth_max]
    n = len(crowd)
    labels = Counter(by_date.get(r["date"], "n/a") for r in crowd)
    total_days = len(panel_rows) or 1
    freq_pct = round(100.0 * n / total_days, 2)
    dominant_share = (max(labels.values()) / n) if n else 0.0
    # distinct if it occurs and is NOT 100% one existing label
    if n == 0:
        verdict = WATCH
    elif freq_pct < 0.5:
        verdict = WATCH
    elif dominant_share >= 0.99:
        verdict = KILL  # entirely a relabel of one existing regime
    else:
        verdict = PASS
    return {"hypothesis": "H09", "n_crowding_days": n, "freq_pct": freq_pct,
            "label_overlap": dict(labels), "dominant_label_share": round(dominant_share, 3),
            "verdict": verdict, "note": "narrow tech + weak breadth identifies a distinct (crowding) state"}


# --- H07: commodity is inflation only with energy confirmation --------------- #
def falsify_h07(panel_rows, timeline, commodity_min=0.05) -> dict:
    by_date = {t["date"]: t["primary_regime"] for t in timeline}
    pos = [r for r in panel_rows if isinstance(r["features"].get("commodity_return_63d"), float)
           and r["features"]["commodity_return_63d"] > commodity_min]
    confirmed = [r for r in pos if r["features"].get("energy_commodity_confirmation", 0) > 0]
    unconfirmed = [r for r in pos if r["features"].get("energy_commodity_confirmation", 0) <= 0]

    def infl_share(rows):
        if not rows:
            return None
        return round(sum(1 for r in rows if by_date.get(r["date"]) == "inflation_commodity") / len(rows), 3)

    s_conf, s_unconf = infl_share(confirmed), infl_share(unconfirmed)
    if s_conf is None or s_unconf is None:
        verdict = WATCH
    elif s_conf > s_unconf:
        verdict = PASS   # confirmation adds inflation signal
    else:
        verdict = KILL   # energy confirmation adds nothing
    return {"hypothesis": "H07", "n_commodity_pos": len(pos), "n_confirmed": len(confirmed),
            "n_unconfirmed": len(unconfirmed), "inflation_share_confirmed": s_conf,
            "inflation_share_unconfirmed": s_unconf, "verdict": verdict,
            "note": "energy-confirmed commodity strength maps to inflation more than unconfirmed"}


def falsify_top5(panel_rows, timeline) -> List[dict]:
    return [falsify_h13(panel_rows), falsify_h11(panel_rows, timeline),
            falsify_h04(timeline), falsify_h09(panel_rows, timeline),
            falsify_h07(panel_rows, timeline)]
