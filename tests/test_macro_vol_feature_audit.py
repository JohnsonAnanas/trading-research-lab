"""Independent macro/vol feature audit (Step 69) on a synthetic lake. No network."""
from __future__ import annotations

import ast
import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features import macro_vol as MV  # noqa: E402
from trading_lab.features import macro_vol_audit as MVA  # noqa: E402

# reuse the synthetic lake builder from the Step-68 test
from test_macro_vol_features import _build_lake  # noqa: E402


class TestMacroVolAudit(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = self._tmp.name
        _build_lake(self.lake)
        self.latest_path = os.path.join(self.lake, "step68_latest.json")
        summary = MV.compute_macro_vol_features(self.lake)
        with open(self.latest_path, "w", encoding="utf-8") as fh:
            json.dump(summary, fh)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_audit_matches_step68(self) -> None:
        res = MVA.audit_macro_vol_features(self.latest_path, self.lake)
        self.assertEqual(res["n_fail"], 0, msg=[c for c in res["checks"] if c["status"] == "FAIL"])
        self.assertIn(res["overall_status"], ("WARN", "PASS"))
        self.assertEqual(res["n_features"], 16)

    def test_audit_detects_mismatch(self) -> None:
        with open(self.latest_path, encoding="utf-8") as fh:
            data = json.load(fh)
        data["latest"]["yield_curve_10y_2y"]["value"] += 0.5
        with open(self.latest_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        res = MVA.audit_macro_vol_features(self.latest_path, self.lake)
        self.assertEqual(res["overall_status"], "FAIL")

    def test_audit_detects_net_liquidity_unit_error(self) -> None:
        with open(self.latest_path, encoding="utf-8") as fh:
            data = json.load(fh)
        data["latest"]["net_liquidity_walcl_rrp_tga"]["value"] *= 2  # wrong units
        with open(self.latest_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        res = MVA.audit_macro_vol_features(self.latest_path, self.lake)
        self.assertEqual(res["overall_status"], "FAIL")

    def test_audit_detects_missing_lineage(self) -> None:
        with open(self.latest_path, encoding="utf-8") as fh:
            data = json.load(fh)
        data["latest"]["dgs10_level"]["source_snapshot_id"] = ""
        with open(self.latest_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        res = MVA.audit_macro_vol_features(self.latest_path, self.lake)
        self.assertEqual(res["overall_status"], "FAIL")

    def test_independent_no_macro_vol_or_calculators_import(self) -> None:
        with open(MVA.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module)
            elif isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
        self.assertFalse(any("macro_vol" in n and "audit" not in n for n in names))
        self.assertFalse(any("calculators" in n for n in names))
        self.assertFalse(any("regime" in n.lower() for n in names))


if __name__ == "__main__":
    unittest.main()
