"""Registry store behaviour: idempotent upserts, FK enforcement, linkage,
queries, and the no-execution-table invariant. Stdlib only, temporary DB.
"""
from __future__ import annotations

import os
import sqlite3
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.registry.models import (  # noqa: E402
    DatasetSnapshotRecord,
    ExperimentRecord,
    FeatureSetRecord,
    HypothesisRecord,
    SourceRecord,
    ThesisRecord,
    content_hash_text,
    stable_json_dumps,
)
from trading_lab.data.registry.store import RegistryStore  # noqa: E402


class TestRegistryStore(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.store = RegistryStore(os.path.join(self._tmp.name, "r.sqlite"))
        self.store.initialize_schema()

    def tearDown(self) -> None:
        self.store.close()
        self._tmp.cleanup()

    def _count(self, table: str) -> int:
        return self.store.connect().execute(
            f"SELECT COUNT(*) AS c FROM {table}"
        ).fetchone()["c"]

    def _seed_source(self, source_id: str = "src_1") -> None:
        self.store.upsert_source(
            SourceRecord(
                name="FRED", source_type="macro",
                point_in_time_support=True, revision_support=True,
                source_id=source_id,
            )
        )

    def _seed_thesis_hypothesis(self) -> None:
        self.store.upsert_thesis(
            ThesisRecord(title="Macro regime", description="d",
                         prior_reasoning="p", falsification_criteria="f",
                         thesis_id="th_1")
        )
        self.store.upsert_hypothesis(
            HypothesisRecord(thesis_id="th_1", title="HY stress",
                             statement="s", expected_edge="e", test_design="t",
                             hypothesis_id="hy_1")
        )

    # 1
    def test_upsert_source_idempotent(self) -> None:
        s = SourceRecord(name="FRED", source_type="macro",
                         point_in_time_support=True, revision_support=True,
                         source_id="src_fred")
        self.store.upsert_source(s)
        self.store.upsert_source(s)
        self.assertEqual(self._count("source"), 1)
        got = self.store.get_source("src_fred")
        self.assertIsNotNone(got)
        self.assertEqual(got.name, "FRED")
        self.assertTrue(got.point_in_time_support)

    # 2
    def test_upsert_dataset_snapshot_idempotent_and_references_source(self) -> None:
        self._seed_source("src_stooq")
        snap = DatasetSnapshotRecord(
            source_id="src_stooq", dataset_name="ohlcv_daily",
            content_hash="abc", schema_version="1",
            known_at_policy="close+delay", snapshot_id="snap_1",
        )
        self.store.upsert_dataset_snapshot(snap)
        self.store.upsert_dataset_snapshot(snap)
        self.assertEqual(self._count("dataset_snapshot"), 1)
        self.assertEqual(self.store.get_dataset_snapshot("snap_1").source_id, "src_stooq")

    def test_dataset_snapshot_fk_requires_existing_source(self) -> None:
        snap = DatasetSnapshotRecord(
            source_id="ghost", dataset_name="x", content_hash="h",
            schema_version="1", known_at_policy="p",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.upsert_dataset_snapshot(snap)

    # 3
    def test_feature_set_unique_name_version(self) -> None:
        fs1 = FeatureSetRecord(name="mom", version="1", definition_hash="d1",
                               feature_set_id="fs_a")
        self.store.upsert_feature_set(fs1)
        self.store.upsert_feature_set(fs1)  # idempotent on PK
        self.assertEqual(self._count("feature_set"), 1)
        fs2 = FeatureSetRecord(name="mom", version="1", definition_hash="d2",
                               feature_set_id="fs_b")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.upsert_feature_set(fs2)

    # 4
    def test_thesis_and_hypothesis_linked(self) -> None:
        self._seed_thesis_hypothesis()
        hy = self.store.get_hypothesis("hy_1")
        self.assertIsNotNone(hy)
        self.assertEqual(hy.thesis_id, "th_1")

    # 5
    def test_experiment_links_hypothesis_snapshot_feature_set(self) -> None:
        self._seed_thesis_hypothesis()
        self._seed_source("src_1")
        self.store.upsert_dataset_snapshot(
            DatasetSnapshotRecord(source_id="src_1", dataset_name="d",
                                  content_hash="h", schema_version="1",
                                  known_at_policy="p", snapshot_id="snap_1")
        )
        self.store.upsert_feature_set(
            FeatureSetRecord(name="f", version="1", definition_hash="d",
                             feature_set_id="fs_1")
        )
        self.store.create_experiment(
            ExperimentRecord(hypothesis_id="hy_1", name="exp1",
                             dataset_snapshot_id="snap_1", feature_set_id="fs_1",
                             config={"lookback": 63}, experiment_id="exp_1")
        )
        got = self.store.get_experiment("exp_1")
        self.assertEqual(got.hypothesis_id, "hy_1")
        self.assertEqual(got.dataset_snapshot_id, "snap_1")
        self.assertEqual(got.feature_set_id, "fs_1")
        self.assertEqual(got.config, {"lookback": 63})
        self.assertTrue(got.config_hash)  # auto-computed

    # 6
    def test_list_hypotheses_for_thesis(self) -> None:
        self.store.upsert_thesis(
            ThesisRecord(title="t", description="d", prior_reasoning="p",
                         falsification_criteria="f", thesis_id="th_1")
        )
        for hid in ("hy_1", "hy_2"):
            self.store.upsert_hypothesis(
                HypothesisRecord(thesis_id="th_1", title=hid, statement="s",
                                 expected_edge="e", test_design="t",
                                 hypothesis_id=hid)
            )
        ids = {h.hypothesis_id for h in self.store.list_hypotheses_for_thesis("th_1")}
        self.assertEqual(ids, {"hy_1", "hy_2"})

    # 7
    def test_list_experiments_for_hypothesis(self) -> None:
        self._seed_thesis_hypothesis()
        for eid in ("exp_1", "exp_2"):
            self.store.create_experiment(
                ExperimentRecord(hypothesis_id="hy_1", name=eid, experiment_id=eid)
            )
        ids = {e.experiment_id for e in self.store.list_experiments_for_hypothesis("hy_1")}
        self.assertEqual(ids, {"exp_1", "exp_2"})

    # 8
    def test_fk_violation_hypothesis_absent_thesis(self) -> None:
        hy = HypothesisRecord(thesis_id="ghost", title="h", statement="s",
                              expected_edge="e", test_design="t")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.upsert_hypothesis(hy)

    # 9
    def test_stable_json_dumps_stable_order(self) -> None:
        self.assertEqual(
            stable_json_dumps({"b": 1, "a": 2}),
            stable_json_dumps({"a": 2, "b": 1}),
        )
        self.assertEqual(stable_json_dumps({"a": 2, "b": 1}), '{"a":2,"b":1}')

    # 10
    def test_content_hash_text_deterministic(self) -> None:
        self.assertEqual(content_hash_text("hello"), content_hash_text("hello"))
        self.assertNotEqual(content_hash_text("hello"), content_hash_text("world"))

    # 11
    def test_no_execution_order_trade_tables(self) -> None:
        rows = self.store.connect().execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        names = {r["name"].lower() for r in rows}
        for forbidden in ("order", "trade", "execution", "broker", "position"):
            for table in names:
                self.assertNotIn(
                    forbidden, table,
                    msg=f"registry table '{table}' looks execution-related",
                )


if __name__ == "__main__":
    unittest.main()
