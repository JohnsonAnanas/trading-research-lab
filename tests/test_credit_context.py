"""Credit context proxy features (Step 93) on a synthetic lake. No network."""
from __future__ import annotations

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
from trading_lab.features import credit_context as CC  # noqa: E402

N = 200


def _build(tmp, closes_by_sym):
    d0 = date.fromisoformat("2020-01-02")
    for sym, closes in closes_by_sym.items():
        rows = [{"instrument_id": f"tiingo:US:{sym}", "date": (d0 + timedelta(days=i)).isoformat(),
                 "open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1000,
                 "known_at": f"{(d0 + timedelta(days=i)).isoformat()}T22:00:00+00:00"}
                for i, c in enumerate(closes)]
        write_jsonl_rows(os.path.join(tmp, "tiingo", "ohlcv_daily_raw", f"tiingo_US_{sym}",
                                      f"snap_{sym.lower()}", "part.jsonl"), rows)


class TestPureCore(unittest.TestCase):
    def test_core(self) -> None:
        f = CC.credit_proxy_features(hyg_ret_63=0.05, tlt_ret_63=0.02, hyg_ret_126=0.08,
                                     tlt_ret_126=0.03, shy_ret_63=0.005, hyg_drawdown=-0.04)
        self.assertAlmostEqual(f["hyg_tlt_relative_63d"], 0.03, places=6)
        self.assertAlmostEqual(f["hyg_tlt_relative_126d"], 0.05, places=6)
        self.assertAlmostEqual(f["hyg_vs_shy_relative"], 0.045, places=6)
        self.assertAlmostEqual(f["hyg_drawdown"], -0.04, places=6)

    def test_core_partial(self) -> None:
        f = CC.credit_proxy_features(0.05, None, None, None, None, -0.02)
        self.assertIn("hyg_drawdown", f)
        self.assertNotIn("hyg_tlt_relative_63d", f)


class TestComputeLatest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = self._tmp.name
        # HYG rises to 120 then falls to 110 (drawdown); TLT flat-ish; SHY tiny rise
        hyg = [100 + i * 0.2 for i in range(150)] + [130 - (i + 1) * 0.5 for i in range(50)]
        tlt = [100 + i * 0.05 for i in range(N)]
        shy = [100 + i * 0.005 for i in range(N)]
        _build(self.lake, {"HYG": hyg, "TLT": tlt, "SHY": shy})
        self.summary = CC.compute_credit_context_features(self.lake)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_features_and_labels(self) -> None:
        for fid in ("hyg_tlt_relative_63d", "hyg_tlt_relative_126d", "hyg_drawdown", "hyg_vs_shy_relative"):
            self.assertIn(fid, self.summary["latest"])
            self.assertTrue(self.summary["latest"][fid]["credit_proxy_price_based"])
            self.assertTrue(self.summary["latest"][fid]["not_oas_pit"])
        self.assertFalse(self.summary["is_trade_signal"])

    def test_drawdown_negative_after_fall(self) -> None:
        # HYG fell from its peak -> drawdown < 0
        self.assertLess(self.summary["latest"]["hyg_drawdown"]["value"], 0)


if __name__ == "__main__":
    unittest.main()
