# Step 46B — OHLCV MVP Ingestion Skeleton Summary

_2026-06-08. Squelette d'ingestion OHLCV MVP (Stooq), **offline-first**. Aucun fetch réseau,
aucune donnée de marché réelle, aucune DB permanente, aucun parquet, aucune stratégie._

## 1. Fichiers créés / modifiés

**Créés**
- `src/trading_lab/data/contracts.py` (records + validation + hash, stdlib)
- `src/trading_lab/data/lake.py` (JSONL helpers)
- `src/trading_lab/data/providers/__init__.py`, `providers/stooq.py` (parser offline)
- `src/trading_lab/data/ingestion/__init__.py`, `ingestion/ohlcv.py` (dry-run par défaut)
- `tests/test_ohlcv_contracts.py`, `tests/test_stooq_provider_offline.py`, `tests/test_ohlcv_ingestion_offline.py`
- `tests/fixtures/stooq/spy_sample.csv` (**8 barres synthétiques**)
- `tools/ingest_ohlcv_mvp.py` (CLI **dry-run only**, pas de `--fetch`)
- `docs/data/ohlcv_ingestion_mvp.md`, `reports/step46B_ohlcv_ingestion_mvp_summary.md`

**Modifié** : aucun fichier existant (skeleton additif ; `.gitignore` couvrait déjà le lake/DB).

## 2. Fixture synthétique — pas de donnée de marché réelle
`tests/fixtures/stooq/spy_sample.csv` = 8 barres **inventées** (valeurs SPY-like plausibles,
Jan 2024), **non téléchargées**. Caractère synthétique documenté ici + dans les tests + la doc.

## 3. API contracts (`contracts.py`)
`InstrumentRecord`, `DailyOHLCVRaw`, `DatasetSnapshot` + helpers `validate_ohlcv_bar`,
`validate_known_at_not_before_event_time`, `compute_rows_hash`, `bar_content_hash`,
`normalize_ticker`, `is_iso_date`, `parse_iso_datetime`, `iso_now`. Règles : prix>0, high/low
cohérents, volume≥0, date ISO, **known_at ≥ event_time**, hash déterministe (hors known_at/ingest_time).

## 4. Parser Stooq offline (`providers/stooq.py`)
`parse_stooq_csv(path, ticker, exchange="US", currency="USD", known_at=None, ingest_time=None)`
→ `list[DailyOHLCVRaw]`. `instrument_id` déterministe `stooq:US:SPY`, `source="stooq"`,
`known_at` défaut = `ingest_time` (**non PIT-robuste**, documenté). **Aucun import réseau**
(vérifié par AST dans les tests).

## 5. Ingestion dry-run (défaut)
`ingest_ohlcv_fixture_to_lake(..., dry_run=True)` : parse + valide + hash, **n'écrit ni lake
ni DB**, retourne le plan. Smoke CLI déterministe :
`content_hash=e219f52a7b502c02a9b165a9b3fcac8774122e4d022bba3f4824d97cca0e2cab`,
`snapshot_id=snap_stooq_e219f52a7b502c02`, `row_count=8`, `written=false`.

## 6. Ingestion write (tempfile)
`dry_run=False` écrit **uniquement** sous le `lake_root` (JSONL) et le `registry_path` **passés
explicitement** par l'appelant (les tests utilisent `tempfile`). Partition :
`<lake>/stooq/ohlcv_daily_raw/<snapshot_id>/part.jsonl`.

## 7. Registry source + dataset_snapshot (tempfile)
`dry_run=False` initialise un `RegistryStore` sur le `registry_path` fourni, upsert un
**`source`** (`stooq`, point_in_time_support=false) et un **`dataset_snapshot`**
(`content_hash` = rows hash, `known_at_policy`, metadata incluant `survivorship_free=false`,
`adjustment_method=raw`). Registre **temporaire**, jamais committé.

## 8. Résultats tests
`python -m unittest discover -s tests` → **41 tests OK** (20 antérieurs + 8 contrats + 5
provider + 8 ingestion). _(Un `ResourceWarning` sqlite bénin peut apparaître — timing GC ;
toutes les connexions sont fermées via `finally`/`tearDown`.)_

## 9. Import-boundary
`python tools/check_import_boundaries.py src` → **exit 0**.
`python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad` → **exit 1** (attendu).
La couche `data` ne dépend ni de `research` ni d'`execution`.

## 10. Confirmations
Aucun fetch réseau (tests + CLI) · aucune donnée de marché réelle (fixture synthétique) ·
aucune DB permanente committée · aucun parquet · aucun backtest · aucune stratégie · aucun
broker/Alpaca · aucun scheduler · ingestion dans `trading_lab.data` (pas `research`). `git
status` propre, `git ls-files` sans `*.db/*.sqlite/*.duckdb/*.parquet/data/lake`.

## 11. Recommandation Step 46C
**Parquet / DuckDB lake adapter** avec **dépendances optionnelles** (pyarrow/duckdb),
toujours sur la **fixture synthétique**, **avant tout réseau** : si pyarrow/duckdb absents →
fallback JSONL ; tests **skippés proprement** quand la dépendance optionnelle manque (les
tests doivent rester verts sans la stack data installée). Le fetch réseau réel reste une
étape **ultérieure et contrôlée** (jamais par défaut, `known_at` PIT-robuste à définir).
