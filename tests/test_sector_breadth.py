"""Sector breadth features + independent audit (Steps 89-90) on a synthetic lake."""
from __future__ import annotations

import ast
import json
import math
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.lake import write_jsonl_rows  # noqa: E402
from trading_lab.features import sector_breadth as SB  # noqa: E402
from trading_lab.features import sector_breadth_audit as SBA  # noqa: E402

ALL_SYMS = SB.SECTOR_ETFS + ("SPY", "DBC")
N = 90


def _build_lake(tmp, slopes):
    d0 = date.fromisoformat("2020-01-02")
    for sym in ALL_SYMS:
        base, slope = 100.0, slopes[sym]
        rows = [{"instrument_id": f"tiingo:US:{sym}", "date": (d0 + timedelta(days=i)).isoformat(),
                 "open": base + slope * i, "high": base + slope * i + 1, "low": base + slope * i - 1,
                 "close": base + slope * i, "volume": 1000,
                 "known_at": f"{(d0 + timedelta(days=i)).isoformat()}T22:00:00+00:00"}
                for i in range(N)]
        write_jsonl_rows(os.path.join(tmp, "tiingo", "ohlcv_daily_raw", f"tiingo_US_{sym}",
                                      f"snap_{sym.lower()}", "part.jsonl"), rows)


# cyclicals rising, defensives flat-ish, XLK steepest, DBC + and XLE +
SLOPES = {s: 0.30 for s in SB.CYCLICAL}
SLOPES.update({s: 0.02 for s in SB.DEFENSIVE})
SLOPES["XLK"] = 0.50
SLOPES["SPY"] = 0.20
SLOPES["DBC"] = 0.15


class TestPureCore(unittest.TestCase):
    def test_core_math(self) -> None:
        rets = {s: 0.10 for s in SB.CYCLICAL}
        rets.update({s: -0.05 for s in SB.DEFENSIVE})
        rets["XLK"] = 0.12
        feats = SB.breadth_features_from_returns(rets, spy_return=0.06, commodity_return=0.08)
        exp_cyc = (0.12 + 6 * 0.10) / 7 - (-0.05)  # XLK=0.12 raises the cyclical mean
        self.assertAlmostEqual(feats["cyclical_vs_defensive_63d"], exp_cyc, places=6)
        self.assertAlmostEqual(feats["tech_vs_market_63d"], 0.12 - 0.06, places=6)
        self.assertEqual(feats["energy_commodity_confirmation"], 1.0)  # XLE>0 & DBC>0
        # breadth: 7 cyclicals positive / 11
        self.assertAlmostEqual(feats["sector_breadth_positive_63d"], 7 / 11, places=6)
        self.assertGreater(feats["sector_dispersion_63d"], 0)

    def test_core_partial_when_missing(self) -> None:
        feats = SB.breadth_features_from_returns({"XLK": 0.1}, spy_return=0.05, commodity_return=None)
        self.assertIn("tech_vs_market_63d", feats)
        self.assertNotIn("sector_dispersion_63d", feats)  # not all 11 present


class TestComputeAndAudit(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = self._tmp.name
        _build_lake(self.lake, SLOPES)
        self.summary = SB.compute_sector_breadth_features(self.lake)
        self.latest_path = os.path.join(self.lake, "step89.json")
        with open(self.latest_path, "w", encoding="utf-8") as fh:
            json.dump(self.summary, fh)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_features_present(self) -> None:
        for fid in ("sector_dispersion_63d", "sector_breadth_positive_63d",
                    "cyclical_vs_defensive_63d", "tech_vs_market_63d",
                    "energy_commodity_confirmation"):
            self.assertIn(fid, self.summary["latest"])
        self.assertFalse(self.summary["is_trade_signal"])

    def test_cyclical_leads_defensive(self) -> None:
        self.assertGreater(self.summary["latest"]["cyclical_vs_defensive_63d"]["value"], 0)

    def test_tech_leads_market(self) -> None:
        self.assertGreater(self.summary["latest"]["tech_vs_market_63d"]["value"], 0)

    def test_audit_matches(self) -> None:
        res = SBA.audit_sector_breadth_features(self.latest_path, self.lake)
        self.assertEqual(res["n_fail"], 0, msg=[c for c in res["checks"] if c["status"] == "FAIL"])
        self.assertEqual(res["overall_status"], "WARN")  # non-PIT caveat

    def test_audit_detects_mismatch(self) -> None:
        with open(self.latest_path, encoding="utf-8") as fh:
            data = json.load(fh)
        data["latest"]["cyclical_vs_defensive_63d"]["value"] += 1.0
        with open(self.latest_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        res = SBA.audit_sector_breadth_features(self.latest_path, self.lake)
        self.assertEqual(res["overall_status"], "FAIL")

    def test_audit_independent(self) -> None:
        with open(SBA.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                mods.add(node.module)
        self.assertFalse(any("sector_breadth" in m and "audit" not in m for m in mods))
        self.assertFalse(any("calculators" in m for m in mods))


if __name__ == "__main__":
    unittest.main()
