"""Synthetic research run skeleton (Step 52): registry tempfile integration."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.registry.store import RegistryStore  # noqa: E402
from trading_lab.research.synthetic_run import (  # noqa: E402
    SYNTHETIC_SNAPSHOT_ID,
    run_synthetic_regime_experiment,
)
from trading_lab.validation.regime_scenarios import (  # noqa: E402
    all_scenarios,
    expected_regime,
)


class TestSyntheticResearchRun(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _count(self, table) -> int:
        store = RegistryStore(self.registry)
        try:
            return store.connect().execute(f"SELECT COUNT(*) AS c FROM {table}").fetchone()["c"]
        finally:
            store.close()

    def test_default_run_classifies_growth(self) -> None:
        res = run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        self.assertEqual(res.regime, "growth_risk_on")

    def test_run_is_not_a_trade_signal(self) -> None:
        res = run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        self.assertFalse(res.is_trade_signal)
        self.assertFalse(res.artifact_summary["is_trade_signal"])

    def test_validation_passed(self) -> None:
        res = run_synthetic_regime_experiment(self.registry, "credit_stress")
        self.assertTrue(res.validation_passed)

    def test_writes_expected_registry_rows(self) -> None:
        run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        for table in ("source", "dataset_snapshot", "feature_set", "thesis",
                      "hypothesis", "experiment", "artifact"):
            self.assertGreaterEqual(self._count(table), 1, msg=table)

    def test_experiment_links_snapshot_and_feature_set(self) -> None:
        res = run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        store = RegistryStore(self.registry)
        try:
            exp = store.get_experiment(res.experiment_id)
            self.assertEqual(exp.dataset_snapshot_id, SYNTHETIC_SNAPSHOT_ID)
            self.assertEqual(exp.feature_set_id, "fs_regime_monitor_v0")
        finally:
            store.close()

    def test_artifact_single_row(self) -> None:
        run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        self.assertEqual(self._count("artifact"), 1)

    def test_no_db_committed_in_repo(self) -> None:
        run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "registry.sqlite")))
        self.assertTrue(os.path.exists(self.registry))

    def test_unknown_scenario_fails_clearly(self) -> None:
        with self.assertRaises(ValueError):
            run_synthetic_regime_experiment(self.registry, "not_a_scenario")

    def test_idempotent_rerun(self) -> None:
        run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        run_synthetic_regime_experiment(self.registry, "growth_risk_on")
        # source/snapshot/feature_set upserted (stable ids) -> still 1 each
        self.assertEqual(self._count("source"), 1)
        self.assertEqual(self._count("dataset_snapshot"), 1)
        self.assertEqual(self._count("feature_set"), 1)


def _make_scenario_run_test(name, expected):
    def t(self):
        res = run_synthetic_regime_experiment(self.registry, name)
        self.assertEqual(res.regime, expected, msg=f"{name} -> {res.regime}")
        self.assertFalse(res.is_trade_signal)
        self.assertTrue(res.validation_passed)
    return t


for _name in all_scenarios():
    setattr(TestSyntheticResearchRun, f"test_run_scenario_{_name}",
            _make_scenario_run_test(_name, expected_regime(_name)))


if __name__ == "__main__":
    unittest.main()
