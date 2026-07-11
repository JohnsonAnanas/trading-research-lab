# Step 46E — Source-Aware Ingestion Gate

_Brancher le catalogue de sources (46D) sur l'ingestion OHLCV (46B/46C). L'ingestion refuse
désormais automatiquement toute source non éligible comme **primary historical OHLCV**._
**Aucun fetch, aucune donnée réelle, aucune DB/parquet permanent, aucune stratégie, aucun
backtest, aucun broker, legacy intact.**

## Ce qui a été fait

`src/trading_lab/data/source_policy.py` est la **policy pure** entre le catalogue 46D
(`sources.py`) et l'ingestion 46B/46C (`ingestion/ohlcv.py`). L'ingestion :

1. **résout** la source (depuis `source_id`, sinon depuis `provider`) ;
2. la **valide avant tout parse/IO** — y compris en dry-run ;
3. refuse via une erreur précise, ou continue avec les métadonnées du catalogue.

### Règles (primary historical OHLCV)

- `status ∈ {approved_mvp, approved_robust}` ;
- `source_type == "ohlcv"` ;
- `yahoo` jamais primaire ; `alpaca` jamais historique (deny-providers) ;
- `fred`/`alfred` (macro) refusés pour OHLCV ;
- provider / `source_id` inconnu refusé.

Erreurs : `SourceNotDeclaredError`, `SourceTypeMismatchError`, `SourceNotAllowedError`
(toutes sous `SourcePolicyError`). Stooq accepté (parser fixture) ; Tiingo passe la policy mais
l'ingestion lève `NotImplementedError` (parser non implémenté).

## Fichiers créés / modifiés

**Créés**
- `src/trading_lab/data/source_policy.py`
- `tests/test_source_policy.py`
- `tests/test_ohlcv_source_aware_ingestion.py`
- `reports/step46E_source_aware_ingestion_summary.md`

**Modifiés**
- `src/trading_lab/data/ingestion/ohlcv.py` (params `source_id`/`usage`, gate, vrai `source_id`
  catalogue, source upsertée via `source_definition_to_registry_record`, metadata source-aware)
- `tests/test_ohlcv_ingestion_offline.py` (assertion nom→provider, `source_id=stooq_ohlcv_mvp`)
- `docs/data/ohlcv_ingestion_mvp.md`, `docs/data/data_source_bootstrap.md`, `README.md`

## Sources acceptées (primary historical OHLCV)

| source_id | provider | statut | accepté | note |
|---|---|---|---|---|
| `stooq_ohlcv_mvp` | stooq | approved_mvp | ✅ | parser fixture présent |
| `tiingo_ohlcv_actions` | tiingo | approved_mvp | ✅ policy | ingestion → `NotImplementedError` |
| `norgate_survivorship_free` | norgate | approved_robust | ✅ policy | pas de parser (futur) |

## Sources refusées et raisons

| source_id | provider | raison | exception |
|---|---|---|---|
| `yahoo_crosscheck` | yahoo | cross-check only (deny provider) | `SourceNotAllowedError` |
| `alpaca_execution_reference` | alpaca | type `execution_reference`, pas `ohlcv` | `SourceTypeMismatchError` |
| `crsp_gold_standard` | crsp | `reference_only` (hors statuts approuvés) | `SourceNotAllowedError` |
| `fred_macro_latest` | fred | type `macro` | `SourceTypeMismatchError` |
| `alfred_macro_vintage` | alfred | type `macro` | `SourceTypeMismatchError` |
| provider inconnu | — | non déclaré au catalogue | `SourceNotDeclaredError` |
| `source_id` inconnu | — | non déclaré au catalogue | `SourceNotDeclaredError` |

## Dry-run Stooq

`ingest_ohlcv_fixture_to_lake(..., dry_run=True)` : valide la source, retourne le plan
(`source_id=stooq_ohlcv_mvp`, `content_hash`, `snapshot_id=snap_stooq_<hash16>`) et **n'écrit
rien** — ni lake, ni registry (vérifié : `os.path.exists` faux pour les deux).

## Refus Yahoo / Alpaca

- Yahoo : `provider="yahoo"` → résout `yahoo_crosscheck` (type ohlcv) → deny-provider →
  `SourceNotAllowedError` (« jamais primaire »).
- Alpaca : `provider="alpaca"` → résout `alpaca_execution_reference` (type `execution_reference`)
  → `SourceTypeMismatchError` (« pas une source OHLCV historique »).

## Registry tempfile (write Stooq)

`dry_run=False` (tempfile uniquement) : `source` upsertée = `stooq_ohlcv_mvp` (provider `stooq`,
notes catalogue) ; `dataset_snapshot.source_id = stooq_ohlcv_mvp` ; `metadata` contient
`survivorship_free=false`, `source_status=approved_mvp`, `priority=P1`, `point_in_time_support`,
`risk_notes`, `usage=primary_historical`, plus `storage_format`/`file_name`. `content_hash`
**inchangé vs 46B** (hash sur la donnée seule).

## Tests + skipped

`python -m unittest discover -s tests` → **111 tests, OK, 7 skipped** (skips = parquet/duckdb
optionnels absents). Passage de 81 → 111 (+30 : `test_source_policy.py`,
`test_ohlcv_source_aware_ingestion.py`).

## Import-boundary

- `python tools/check_import_boundaries.py src` → exit **0** (aucune violation).
- `python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad` → exit **1**
  (violation attendue : `research` importe `execution_quarantine`).

## Confirmation contraintes

✅ Aucun fetch réseau. ✅ Aucune donnée réelle (fixture synthétique 8 barres).
✅ Aucune DB/parquet permanent (tempfiles uniquement). ✅ Aucune stratégie / backtest / broker.
✅ Legacy intact. ✅ `git status` propre attendu après commit.

## Recommandation (Step 48 / 46F)

Ne **pas** enchaîner sur le fetch réel. Prochain gros bloc : **Feature Store v0 + Market Regime
Data Requirements** — le regime monitor est central dans le blueprint Step 47.
