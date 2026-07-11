# Synthetic Research Pipeline v0

_Step 49-52. Le pipeline de recherche **entièrement synthétique** du Trading Lab, de bout en
bout. **Aucune donnée réelle, aucun réseau, aucune stratégie, aucun backtest, aucun signal de
trading, aucun ordre.** Il prouve l'architecture avant tout branchement de vraies données._

## Chaîne

```
make_synthetic_series ─▶ calculators (PIT, no-lookahead)
        │
scenario_feature_values (FeatureValue synthétiques, Step 48)
        │
no_lookahead.assert_no_lookahead ─▶ (échec dur si fuite temporelle)
        │
MarketRegimeMonitor.classify ─▶ RegimeClassification (is_trade_signal=False)
        │
RegistryStore (tempfile) : source/dataset_snapshot/feature_set/thesis/hypothesis/experiment/artifact
        │
SyntheticResearchRunResult + résumé JSON
```

## Où

- `src/trading_lab/research/synthetic_run.py` — `run_synthetic_regime_experiment(registry_path,
  scenario_name)` → `SyntheticResearchRunResult`.

## Frontières d'import (rappel)

`research` **peut** importer `features`, `validation`, `data` ; il **ne doit jamais** importer
`execution_quarantine` ni rien de broker (`alpaca`, `broker`, `order_manager`, `paper_track`).
Vérifié par `tools/check_import_boundaries.py` (exit 1 sur la fixture `import_boundary_bad`).

## Intégration registre (45F)

Le run écrit, dans un `RegistryStore` **fourni par l'appelant** (tempfile en test) :
`source(synthetic_source)`, `dataset_snapshot(snap_synthetic_regime_test)`,
`feature_set(fs_regime_monitor_v0)` (avec le `definition_hash` du Step 48), `thesis`,
`hypothesis`, `experiment` (liant snapshot + feature_set), et une ligne `artifact` (métadonnées
du résumé). **Aucune DB permanente committée.** Un scénario inconnu lève `ValueError`.

## Garanties

- `result.is_trade_signal` est **False** ; le résumé d'artefact porte `uses_real_data=false`,
  `uses_network=false`, `is_trade_signal=false`.
- `validation_passed` reflète le harnais no-lookahead (séries + valeurs).
- Le régime obtenu correspond au régime attendu du scénario (13/13).

## Hors scope (et prochain pas)

Pas d'ingestion réelle, pas de provider fetch, pas de stratégie/portfolio/ordre/exécution. Le
**Step 53** introduira un **objet plan de fetch** P1 (dry-run, sans réseau) puis **un seul fetch
Stooq explicite sous GO** de Damien. Résumé global :
[`../../reports/step49_52_synthetic_pipeline_summary.md`](../../reports/step49_52_synthetic_pipeline_summary.md).
