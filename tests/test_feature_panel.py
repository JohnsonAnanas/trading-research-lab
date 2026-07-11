"""Unified feature panel (Step 70). Synthetic JSON inputs, no network."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.panel import BLOCKED, READY, WARN, build_latest_panel  # noqa: E402


def _write(tmp, name, obj):
    path = os.path.join(tmp, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)
    return path


PRICE_LATEST = {"latest": {
    "spy_return_63d": {"value": 0.08, "family": "price_trend", "supporting": False},
    "rsp_return_63d": {"value": 0.04, "family": "price_trend", "supporting": True},
}}
MACRO_LATEST = {"latest": {
    "dgs10_level": {"value": 4.55, "point_in_time_caveat": True, "source_provider": "fred",
                    "limited_history": False, "reference_date": "2026-06-05"},
    "hy_oas_level": {"value": 2.76, "point_in_time_caveat": False, "source_provider": "alfred",
                     "limited_history": True, "reference_date": "2026-06-05"},
}}


class TestPanel(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _paths(self, price_audit, macro_audit):
        return (
            _write(self.tmp, "p_latest.json", PRICE_LATEST),
            _write(self.tmp, "m_latest.json", MACRO_LATEST),
            _write(self.tmp, "p_audit.json", price_audit),
            _write(self.tmp, "m_audit.json", macro_audit),
        )

    def test_warn_when_caveats_no_fail(self) -> None:
        paths = self._paths({"overall_status": "WARN", "checks": [{"feature_id": "spy_return_63d", "status": "WARN"}]},
                            {"overall_status": "WARN", "checks": [{"feature_id": "dgs10_level", "status": "WARN"}]})
        panel = build_latest_panel(*paths)
        self.assertEqual(panel["panel_status"], WARN)
        self.assertEqual(panel["n_features"], 4)
        self.assertIn("spy_return_63d", panel["features"])
        self.assertIn("hy_oas_level", panel["features"])

    def test_blocked_when_audit_fail(self) -> None:
        paths = self._paths({"overall_status": "WARN", "checks": []},
                            {"overall_status": "FAIL", "checks": [{"feature_id": "dgs10_level", "status": "FAIL"}]})
        panel = build_latest_panel(*paths)
        self.assertEqual(panel["panel_status"], BLOCKED)

    def test_feature_audit_status_and_caveats(self) -> None:
        paths = self._paths({"overall_status": "WARN", "checks": [{"feature_id": "spy_return_63d", "status": "WARN"}]},
                            {"overall_status": "WARN", "checks": [{"feature_id": "hy_oas_level", "status": "WARN"}]})
        panel = build_latest_panel(*paths)
        self.assertEqual(panel["features"]["spy_return_63d"]["audit_status"], "WARN")
        self.assertTrue(any("supporting" in c for c in panel["features"]["rsp_return_63d"]["caveats"]))
        self.assertTrue(any("limited_history" in c for c in panel["features"]["hy_oas_level"]["caveats"]))

    def test_no_signal(self) -> None:
        paths = self._paths({"overall_status": "WARN", "checks": []}, {"overall_status": "WARN", "checks": []})
        panel = build_latest_panel(*paths)
        self.assertFalse(panel["is_trade_signal"])
        self.assertFalse(panel["uses_regime_classification"])


if __name__ == "__main__":
    unittest.main()
