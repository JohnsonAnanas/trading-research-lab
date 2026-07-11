"""Daily market-intelligence report (Steps 97-98), read-only.

Turns the latest day of the historical feature panel into a human report
(Markdown) and a stable machine artifact (JSON) for a future UI/API. It is an
**observation, never a trading signal**: ``is_trade_signal=false``, no buy/sell,
no allocation. Thresholds are illustrative/not calibrated.
"""
from __future__ import annotations

from types import SimpleNamespace
from typing import Dict, List, Optional

from ..validation.regime_monitor import NOT_A_TRADING_SIGNAL, REQUIRED_FEATURES, MarketRegimeMonitor

SCHEMA_VERSION = "1"
THRESHOLDS_NOTE = ("Regime thresholds are ILLUSTRATIVE and NOT calibrated. This is a read-only "
                   "market-state observation — not a trading signal, not an allocation.")


def _classify(monitor, row):
    fvs = [SimpleNamespace(feature_id=k, value=v) for k, v in row.get("features", {}).items()]
    return monitor.classify(fvs, row["date"])


def build_daily_intel(panel_rows: List[dict], feature_caveats: Optional[Dict[str, str]] = None,
                      active_watches: Optional[List[dict]] = None) -> dict:
    """Build the daily intel dict from the panel rows (last day + change vs previous).

    ``active_watches`` (Step 139): read-only list of pre-registered hypothesis watches
    (e.g. H09 pending episodes, days-until-measurable). NO results/returns are shown
    before maturity — only status and timing.
    """
    if not panel_rows:
        raise ValueError("empty panel")
    monitor = MarketRegimeMonitor()
    last = panel_rows[-1]
    prev = panel_rows[-2] if len(panel_rows) >= 2 else None
    c = _classify(monitor, last)
    cp = _classify(monitor, prev) if prev else None

    no_clear_reason = None
    if c.primary_regime == "no_clear_signal":
        no_clear_reason = ("no regime signature matched and no positive range evidence "
                           "(the monitor abstains; not actionable)")
    elif c.primary_regime == "unknown":
        no_clear_reason = f"insufficient inputs ({len(c.missing_features)} required features missing)"

    changed = {
        "regime_changed": bool(cp and cp.primary_regime != c.primary_regime),
        "previous_date": cp.asof_date if cp else None,
        "previous_regime": cp.primary_regime if cp else None,
        "confidence_delta": round(c.confidence - cp.confidence, 3) if cp else None,
        "transition_risk_delta": round(c.transition_risk - cp.transition_risk, 3) if cp else None,
    }

    present = set(last.get("features", {}))
    n_missing = len(set(REQUIRED_FEATURES) - present)

    return {
        "schema_version": SCHEMA_VERSION,
        "report": "daily_market_intel",
        "asof_date": c.asof_date,
        "primary_regime": c.primary_regime,
        "secondary_regimes": c.secondary_regimes,
        "confidence": c.confidence,
        "severity": c.severity,
        "transition_risk": c.transition_risk,
        "evidence": c.evidence,
        "contradictions": c.contradictions,
        "no_clear_reason": no_clear_reason,
        "data_freshness": {
            "panel_asof": last["date"],
            "n_features_present": len(present),
            "n_required_missing": n_missing,
        },
        "feature_caveats": feature_caveats or {
            "prices_fred_cboe": "known_at = fetch time (non-PIT MVP, D+1 gate)",
            "alfred": "PIT vintages",
            "credit_oas": "PIT but short history (2023-06+)",
            "credit_proxy": "HYG/TLT/SHY price-based context (non-PIT, not OAS)",
        },
        "data_quality_status": "ok" if n_missing == 0 else f"{n_missing} required features missing",
        "changed_vs_previous": changed,
        "active_preregistered_watches": active_watches or [],
        "explanation": monitor.explain(c),
        "thresholds_note": THRESHOLDS_NOTE,
        "not_a_trading_signal": NOT_A_TRADING_SIGNAL,
        "is_trade_signal": False,
        "uses_strategy": False,
        "uses_backtest": False,
    }


def render_markdown(intel: dict) -> str:
    ch = intel["changed_vs_previous"]
    lines = [
        "# Daily Market Intelligence (read-only)",
        "",
        f"> ⚠️ **NOT A TRADING SIGNAL.** {intel['thresholds_note']}",
        "",
        f"**As of:** {intel['asof_date']}  ·  **Data quality:** {intel['data_quality_status']}",
        "",
        "## Regime",
        f"- **Primary:** `{intel['primary_regime']}`  (confidence {intel['confidence']}, "
        f"severity {intel['severity']}, transition_risk {intel['transition_risk']})",
        f"- **Secondary:** {', '.join(intel['secondary_regimes']) or '(none)'}",
    ]
    if intel["no_clear_reason"]:
        lines.append(f"- **No-clear reason:** {intel['no_clear_reason']}")
    lines += ["", "## Evidence (positive)"]
    lines += [f"- {e}" for e in intel["evidence"]] or ["- (none)"]
    if intel["contradictions"]:
        lines += ["", "## Contradictions"] + [f"- {x}" for x in intel["contradictions"]]
    lines += [
        "", "## What changed vs previous available day",
        f"- previous: {ch['previous_date']} → `{ch['previous_regime']}` "
        f"(regime_changed={ch['regime_changed']})",
        f"- confidence Δ {ch['confidence_delta']}, transition_risk Δ {ch['transition_risk_delta']}",
        "", "## Data freshness & caveats",
        f"- panel asof {intel['data_freshness']['panel_asof']}, "
        f"{intel['data_freshness']['n_features_present']} features present, "
        f"{intel['data_freshness']['n_required_missing']} required missing",
    ]
    lines += [f"- {k}: {v}" for k, v in intel["feature_caveats"].items()]
    watches = intel.get("active_preregistered_watches", [])
    if watches:
        lines += ["", "## Active pre-registered watches (read-only, NO result yet)"]
        for w in watches:
            lines.append(
                f"- **{w.get('hypothesis')}** [{w.get('status')}]: {w.get('detail', '')}")
    lines += ["", f"_{intel['not_a_trading_signal']}_"]
    return "\n".join(lines) + "\n"
