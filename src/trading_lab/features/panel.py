"""Unified latest Feature Panel (Step 70).

Assembles the Step-61 price/cross-asset features and the Step-68 macro/vol
features into one read-only panel, attaching each feature's audit status
(Step 62 / Step 69) and data caveats. **No interpretation, no regime, no signal,
no strategy, no backtest.**

Panel status:
- ``BLOCKED`` if any audit verdict is FAIL,
- ``WARN`` if no FAIL but caveats/warnings exist,
- ``READY_READ_ONLY`` if clean.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

READY, WARN, BLOCKED = "READY_READ_ONLY", "WARN", "BLOCKED"


def _load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _audit_status_by_feature(audit: dict) -> dict:
    """Map feature_id -> audit status from a Step-62/69 audit JSON (checks list)."""
    out = {}
    for c in audit.get("checks", []):
        out[c.get("feature_id")] = c.get("status")
    return out


def build_latest_panel(
    price_latest_path: str, macro_latest_path: str,
    price_audit_path: str, macro_audit_path: str,
) -> dict:
    price = _load(price_latest_path)
    macro = _load(macro_latest_path)
    price_audit = _load(price_audit_path)
    macro_audit = _load(macro_audit_path)

    price_status = _audit_status_by_feature(price_audit)
    macro_status = _audit_status_by_feature(macro_audit)

    features: dict = {}

    for fid, info in price.get("latest", {}).items():
        caveats = []
        if info.get("supporting"):
            caveats.append("supporting (not in Step-48 catalogue)")
        caveats.append("known_at=fetch_time MVP (non-PIT)")
        features[fid] = {
            "value": info.get("value"), "group": "price_cross_asset",
            "family": info.get("family"), "audit_status": price_status.get(fid, "UNAUDITED"),
            "caveats": caveats,
        }

    for fid, info in macro.get("latest", {}).items():
        caveats = []
        if info.get("point_in_time_caveat"):
            caveats.append(f"non-PIT ({info.get('source_provider')})")
        else:
            caveats.append(f"PIT vintage ({info.get('source_provider')})")
        if info.get("limited_history"):
            caveats.append("limited_history (~3y)")
        features[fid] = {
            "value": info.get("value"), "group": "macro_vol",
            "family": info.get("source_provider"), "audit_status": macro_status.get(fid, "UNAUDITED"),
            "caveats": caveats, "reference_date": info.get("reference_date"),
        }

    audits = {
        "price_cross_asset": price_audit.get("overall_status"),
        "macro_vol": macro_audit.get("overall_status"),
    }
    any_fail = "FAIL" in audits.values() or any(
        f["audit_status"] == "FAIL" for f in features.values()
    )
    any_warn = ("WARN" in audits.values()
                or any(f["audit_status"] == "WARN" for f in features.values())
                or any(f["caveats"] for f in features.values()))
    panel_status = BLOCKED if any_fail else (WARN if any_warn else READY)

    return {
        "step": "70",
        "panel_status": panel_status,
        "n_features": len(features),
        "n_blocking_fail": sum(1 for f in features.values() if f["audit_status"] == "FAIL"),
        "audits": audits,
        "feature_ids": sorted(features),
        "features": features,
        "is_trade_signal": False,
        "uses_regime_classification": False,
        "uses_strategy": False,
        "uses_backtest": False,
        "note": "read-only feature panel; no interpretation/regime/signal",
    }
