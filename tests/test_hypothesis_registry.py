"""Hypothesis registry integration (Step 103): schema + idempotence. No network."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.registry.store import RegistryStore  # noqa: E402
from trading_lab.research.hypotheses_v0 import all_hypotheses  # noqa: E402
from trading_lab.research.hypothesis_registry import apply_status_map, register_hypotheses  # noqa: E402

HYPS = all_hypotheses()
AVAILABLE = {f for h in HYPS for f in h.feature_dependencies} - {"skew_25d_spx"}


class TestHypothesisRegistry(unittest.TestCase):
    def setUp(self) -> None:
        self.store = RegistryStore(":memory:")

    def tearDown(self) -> None:
        self.store.close()

    def test_register_and_schema(self) -> None:
        res = register_hypotheses(self.store, HYPS, AVAILABLE)
        self.assertEqual(res["n_hypotheses"], 20)
        self.assertEqual(res["n_research_ready"] + res["n_idea"], 20)
        h01 = self.store.get_hypothesis("hyp_H01")
        self.assertIsNotNone(h01)
        self.assertIn("FALSIFY IF", h01.test_design)
        self.assertEqual(h01.metadata["category"], "regime_transition")
        # H20 depends on paid skew -> IDEA
        self.assertEqual(self.store.get_hypothesis("hyp_H20").status, "IDEA")

    def test_idempotent(self) -> None:
        register_hypotheses(self.store, HYPS, AVAILABLE)
        register_hypotheses(self.store, HYPS, AVAILABLE)  # twice
        n_hyp = self.store.connect().execute("SELECT COUNT(*) AS c FROM hypothesis").fetchone()["c"]
        n_th = self.store.connect().execute("SELECT COUNT(*) AS c FROM thesis").fetchone()["c"]
        self.assertEqual(n_hyp, 20)
        self.assertEqual(n_th, 8)  # one thesis per category

    def test_apply_status_map_idempotent(self) -> None:
        register_hypotheses(self.store, HYPS, AVAILABLE)
        smap = {"H09": "ACTIVE_OOS_WATCH", "H07": "RESEARCH_READY_WAITING",
                "H13": "RESEARCH_READY_WAITING", "H11": "KILL", "H04": "KILL"}
        apply_status_map(self.store, smap)
        apply_status_map(self.store, smap)  # twice -> idempotent
        self.assertEqual(self.store.get_hypothesis("hyp_H09").status, "ACTIVE_OOS_WATCH")
        self.assertEqual(self.store.get_hypothesis("hyp_H11").status, "KILL")
        self.assertEqual(self.store.get_hypothesis("hyp_H07").status, "RESEARCH_READY_WAITING")
        n = self.store.connect().execute("SELECT COUNT(*) AS c FROM hypothesis").fetchone()["c"]
        self.assertEqual(n, 20)

    def test_apply_status_unknown_raises(self) -> None:
        register_hypotheses(self.store, HYPS, AVAILABLE)
        with self.assertRaises(KeyError):
            apply_status_map(self.store, {"H99": "KILL"})

    def test_status_reflects_coverage(self) -> None:
        # with skew available, H20 becomes RESEARCH_READY
        res_full = register_hypotheses(self.store, HYPS, AVAILABLE | {"skew_25d_spx"})
        self.assertEqual(self.store.get_hypothesis("hyp_H20").status, "RESEARCH_READY")
        self.assertEqual(res_full["n_idea"], 0)


if __name__ == "__main__":
    unittest.main()
