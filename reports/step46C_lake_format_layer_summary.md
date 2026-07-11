# Step 46C — Lake Format Layer Summary

_2026-06-08. Couche de formats du data lake : **JSONL** (stdlib, garanti) + **Parquet**
(optionnel, pyarrow) + **DuckDB** (optionnel, in-memory, requête de fichiers locaux). Aucune
donnée réelle, aucun fetch, aucune stratégie, aucun backtest. Le système reste fonctionnel en
JSONL ; parquet/DuckDB ne s'activent que si la stack est présente._

## 1. Fichiers créés / modifiés

**Créés**
- `src/trading_lab/data/lake_formats.py` (JSONL + parquet optionnel + dispatch format)
- `src/trading_lab/data/duckdb_catalog.py` (DuckDB optionnel, in-memory)
- `tests/test_lake_formats.py`, `tests/test_duckdb_catalog_optional.py`, `tests/test_ohlcv_ingestion_formats.py`
- `reports/step46C_lake_format_layer_summary.md` (ce fichier)

**Modifiés**
- `src/trading_lab/data/lake.py` (`dataset_partition_path(..., format=)` → `part.jsonl`/`part.parquet`)
- `src/trading_lab/data/ingestion/ohlcv.py` (`output_format="jsonl"` param + `storage_format`/`file_name` dans la metadata + `IngestionResult.storage_format`)
- `docs/data/ohlcv_ingestion_mvp.md`, `README.md`

## 2. JSONL = fallback garanti ✔
JSONL est **stdlib only**, toujours disponible, format par défaut de l'ingestion. Roundtrip
testé ; les champs `known_at`/`event_time`/`ingest_time`/`content_hash` **survivent** au
roundtrip.

## 3. Parquet = optionnel (pyarrow) ✔
`write_parquet_dataset`/`read_parquet_dataset` détectent `pyarrow` via
`importlib.util.find_spec`. **Absent → `MissingOptionalDependency("pyarrow")`** (jamais
d'échec global). Parquet **jamais obligatoire** ; les tests parquet se **skippent** sans pyarrow.

## 4. DuckDB = optionnel / in-memory ✔
`duckdb_catalog` (`query_dataset`, `count_rows`, `describe_dataset`) requête des fichiers
locaux **uniquement via une connexion `:memory:`** — **aucun `.duckdb` permanent** créé.
Absent → `MissingOptionalDependency("duckdb")`. JSONL via `read_json_auto`, parquet via
`read_parquet`.

## 5. Résultat tests
`python -m unittest discover -s tests` → **62 tests, OK (skipped=7)**.
(41 antérieurs + 21 nouveaux ; 9 lake_formats, 5 duckdb, 7 ingestion_formats.)
Les tests « dépendance absente → raise » (`pyarrow`/`duckdb`) ont **tourné et passé**.

## 6. Import-boundary
`src` → **exit 0** · fixture bad import → **exit 1** (attendu). `data` ⊅ `research`/`execution`.

## 7. Nombre de tests skippés (dépendances absentes ici)
**7 skippés** (pyarrow et duckdb non installés dans cet environnement) :
- `test_parquet_roundtrip`, `test_parquet_preserves_pit_fields` (pyarrow)
- `test_write_parquet_part`, `test_registry_storage_format_parquet` (pyarrow)
- `test_count_rows_jsonl`, `test_no_permanent_duckdb_file` (duckdb)
- `test_describe_parquet` (duckdb + pyarrow)

> C'est le **comportement attendu** : l'absence de pyarrow/duckdb n'est **pas** un échec ; la
> suite reste verte et le système fonctionne en JSONL.

## 8. Confirmations
Aucun fetch réseau · aucune donnée de marché réelle (fixture synthétique) · aucune DB
permanente · aucun parquet permanent (parquet de test sous `tempfile` uniquement) · aucun
backtest · aucune stratégie · aucun broker/Alpaca · aucun scheduler. `git ls-files` → **0**
`*.db/*.sqlite/*.duckdb/*.parquet/data/lake`.

## 9. APIs

**`lake_formats.py`** : `MissingOptionalDependency` · `optional_dependency_available(module)` ·
`rows_to_dicts(rows)` · `write_jsonl_dataset`/`read_jsonl_dataset` · `write_parquet_dataset`/
`read_parquet_dataset` (pyarrow) · `write_dataset`/`read_dataset(path, format)` ·
`infer_dataset_format(path)`.

**`duckdb_catalog.py`** : `duckdb_available()` · `query_dataset(path, sql=None)` ·
`count_rows(path)` · `describe_dataset(path)` → `{row_count, columns, format}`. Connexion
in-memory ; lève `MissingOptionalDependency` si duckdb absent.

## 10. Recommandation Step 46D — **Data source registry bootstrap (aucun fetch)**
Définitions **statiques** des sources (Stooq, Tiingo, Norgate, CRSP, Yahoo, Alpaca) — type,
support point-in-time/révision, licence, statut survivorship — enregistrées dans un registre
**temporaire** (`RegistryStore.upsert_source`). Aucun fetch, aucune donnée. Prépare le
**premier vrai fetch contrôlé** qui ne viendra **qu'après** (avec un `known_at` PIT-robuste,
pas `= ingest_time`).
