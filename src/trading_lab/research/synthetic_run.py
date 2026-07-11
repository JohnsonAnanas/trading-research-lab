"""Synthetic research run skeleton (Step 52, stdlib only).

Runs a fully **synthetic** experiment end-to-end and records its metadata into a
caller-provided (tempfile) experiment registry:

  1. build a synthetic series + compute one feature (calculator path),
  2. build the scenario's synthetic feature values,
  3. validate no-lookahead,
  4. classify the regime (read-only),
  5. write source / dataset_snapshot / feature_set / thesis / hypothesis /
     experiment / artifact rows,
  6. return a summary.

**No strategy, no backtest, no trading signal, no order, no execution, no real
data, no network.** ``is_trade_signal`` is always False. ``research`` may import
``features``/``validation``/``data`` but never anything broker-related (enforced
by the import-boundary checker).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..data.contracts import iso_now
from ..data.registry.models import (
    DatasetSnapshotRecord,
    ExperimentRecord,
    FeatureSetRecord,
    HypothesisRecord,
    SourceRecord,
    ThesisRecord,
    content_hash_text,
    new_id,
    stable_json_dumps,
)
from ..data.registry.store import RegistryStore
from ..features.calculators import simple_return
from ..features.definitions import regime_monitor_feature_set
from ..features.time_series import make_synthetic_series
from ..validation.no_lookahead import (
    assert_no_lookahead,
    validate_series_no_lookahead,
)
from ..validation.regime_monitor import MarketRegimeMonitor
from ..validation.regime_scenarios import expected_regime, scenario_feature_values

SYNTHETIC_SOURCE_ID = "synthetic_source"
SYNTHETIC_SNAPSHOT_ID = "snap_synthetic_regime_test"


@dataclass
class SyntheticResearchRunResult:
    run_id: str
    thesis_id: str
    hypothesis_id: str
    experiment_id: str
    asof_date: str
    regime: str
    confidence: float
    validation_passed: bool
    is_trade_signal: bool
    registry_path: str
    artifact_summary: dict = field(default_factory=dict)


def run_synthetic_regime_experiment(
    registry_path: str,
    scenario_name: str = "growth_risk_on",
    asof_date: str = "2026-01-15",
) -> SyntheticResearchRunResult:
    """Run a synthetic regime experiment and persist its metadata to ``registry_path``.

    ``registry_path`` must be a caller-owned path (tests use a tempfile). Raises
    ``ValueError`` for an unknown scenario.
    """
    # -- 0. resolve scenario (clear failure on unknown) --------------------- #
    try:
        expected = expected_regime(scenario_name)
    except KeyError:
        raise ValueError(f"unknown scenario: {scenario_name!r}")

    # -- 1. synthetic series + a calculator (demonstrate the PIT calc path) - #
    demo_series = make_synthetic_series(
        "synthetic:DEMO", "2025-09-01", [100.0 + i for i in range(120)],
        source_snapshot_id=SYNTHETIC_SNAPSHOT_ID,
    )
    series_validation = validate_series_no_lookahead(demo_series, asof_date)
    demo_return_63d = simple_return(demo_series, asof_date, 63)

    # -- 2. scenario feature values ----------------------------------------- #
    values = scenario_feature_values(scenario_name, asof_date=asof_date)

    # -- 3. no-lookahead validation ----------------------------------------- #
    value_validation = assert_no_lookahead(values, asof_date)
    validation_passed = series_validation.passed and value_validation.passed

    # -- 4. classify regime (read-only) ------------------------------------- #
    monitor = MarketRegimeMonitor()
    classification = monitor.classify(values, asof_date)
    assert classification.is_trade_signal is False  # hard invariant

    # -- 5. registry metadata (tempfile; no permanent DB) ------------------- #
    fs = regime_monitor_feature_set()
    run_id = new_id("synrun")
    artifact_summary = {
        "run_id": run_id,
        "scenario": scenario_name,
        "asof_date": asof_date,
        "primary_regime": classification.primary_regime,
        "confidence": classification.confidence,
        "severity": classification.severity,
        "transition_risk": classification.transition_risk,
        "validation_passed": validation_passed,
        "demo_simple_return_63d": demo_return_63d,
        "is_trade_signal": False,
        "uses_real_data": False,
        "uses_network": False,
    }

    store = RegistryStore(registry_path)
    try:
        store.initialize_schema()
        store.upsert_source(SourceRecord(
            name="Synthetic source (test)", source_type="synthetic",
            point_in_time_support=True, revision_support=False, provider="synthetic",
            license="n/a", notes="Synthetic-only; no real data, no network.",
            source_id=SYNTHETIC_SOURCE_ID,
        ))
        store.upsert_dataset_snapshot(DatasetSnapshotRecord(
            source_id=SYNTHETIC_SOURCE_ID, dataset_name="synthetic_regime_features",
            content_hash=content_hash_text(stable_json_dumps(artifact_summary)),
            schema_version="1", known_at_policy="synthetic_known_at_equals_event_plus_lag",
            asset_universe="synthetic", start_date=asof_date, end_date=asof_date,
            metadata={"synthetic": True, "scenario": scenario_name},
            snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        ))
        store.upsert_feature_set(FeatureSetRecord(
            name=fs.name, version=fs.version, definition_hash=fs.definition_hash,
            known_at_required=True, metadata={"synthetic_run": True},
            feature_set_id=fs.feature_set_id,
        ))
        thesis = ThesisRecord(
            title="Synthetic regime monitor smoke",
            description="End-to-end synthetic pipeline check (no real data, no strategy).",
            prior_reasoning="If the PIT plumbing is correct, synthetic features should "
                            "classify a known scenario without lookahead.",
            falsification_criteria="Run fails if lookahead is detected or the scenario's "
                                   "expected regime is not produced.",
            status="RESEARCH_READY",
        )
        store.upsert_thesis(thesis)
        hypothesis = HypothesisRecord(
            thesis_id=thesis.thesis_id,
            title="Synthetic features can classify regime without lookahead",
            statement="Given synthetic PIT feature values, the rule-based monitor "
                      "selects the intended regime with is_trade_signal=False.",
            expected_edge="none — this is infrastructure validation, not an edge.",
            test_design="Classify each synthetic scenario; assert no-lookahead passes.",
            status="RESEARCH_READY",
        )
        store.upsert_hypothesis(hypothesis)
        experiment = ExperimentRecord(
            hypothesis_id=hypothesis.hypothesis_id,
            name=f"synthetic_regime_run::{scenario_name}",
            status="RESEARCH_READY",
            dataset_snapshot_id=SYNTHETIC_SNAPSHOT_ID,
            feature_set_id=fs.feature_set_id,
            config={"scenario": scenario_name, "asof_date": asof_date,
                    "is_trade_signal": False},
            notes="Synthetic smoke run; no strategy, no backtest, no order.",
        )
        store.create_experiment(experiment)
        _insert_artifact(store, experiment.experiment_id, run_id, artifact_summary)
    finally:
        store.close()

    return SyntheticResearchRunResult(
        run_id=run_id, thesis_id=thesis.thesis_id, hypothesis_id=hypothesis.hypothesis_id,
        experiment_id=experiment.experiment_id, asof_date=asof_date,
        regime=classification.primary_regime, confidence=classification.confidence,
        validation_passed=validation_passed, is_trade_signal=False,
        registry_path=registry_path, artifact_summary=artifact_summary,
    )


def _insert_artifact(
    store: RegistryStore, experiment_id: str, run_id: str, summary: dict
) -> str:
    """Insert an artifact row (the store has no typed helper for it yet)."""
    artifact_id = new_id("art")
    store.connect().execute(
        """
        INSERT INTO artifact(artifact_id, run_id, experiment_id, artifact_type,
            path, content_hash, created_at, metadata_json)
        VALUES(?, NULL, ?, ?, ?, ?, ?, ?)
        """,
        (
            artifact_id, experiment_id, "synthetic_regime_summary",
            f"memory://synthetic/{run_id}.json",
            content_hash_text(stable_json_dumps(summary)), iso_now(),
            stable_json_dumps(summary),
        ),
    )
    store.connect().commit()
    return artifact_id
