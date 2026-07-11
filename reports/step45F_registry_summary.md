# Step 45F — Catalog & Experiment Registry Summary

_2026-06-08. Registre minimal du Trading Lab : sources, snapshots, thèses, hypothèses,
expériences, validations, artefacts, décisions. **Infrastructure de traçabilité seulement** —
aucune stratégie, aucune donnée de marché, aucune DB permanente committée, aucun fetch,
aucun broker._

## Fichiers créés / modifiés

**Créés**
- `src/trading_lab/data/registry/__init__.py` (réexporte `RegistryStore`)
- `src/trading_lab/data/registry/schema.sql` (schéma versionné, 11 tables)
- `src/trading_lab/data/registry/models.py` (6 dataclasses + utils déterministes)
- `src/trading_lab/data/registry/store.py` (`RegistryStore`, SQLite stdlib)
- `tests/test_registry_schema.py` (4 tests)
- `tests/test_registry_store.py` (16 tests)
- `docs/architecture/experiment_registry.md`
- `reports/step45F_registry_summary.md` (ce fichier)

**Modifiés**
- `README.md` (ajout du registre dans l'arborescence)
- `pyproject.toml` (package-data `*.sql` — **aucune dépendance ajoutée**)

## Tables créées (11)

`schema_migrations`, `source`, `dataset_snapshot`, `feature_set`, `thesis`, `hypothesis`,
`experiment`, `backtest_run`, `validation_result`, `artifact`, `decision`.
**Aucune** table order / trade / position / broker / execution (invariant testé).

## registry.sqlite permanent NON committé

`*.sqlite` / `*.db` / `*.duckdb` sont dans `.gitignore`. Le registre est reproductible
depuis `schema.sql` ; les tests utilisent une DB **temporaire** (`tempfile`) détruite en
`tearDown`. `git status` confirme qu'aucune DB n'est suivie.

## Résultats de validation (exécutés)

| Commande | Attendu | Résultat |
|---|---|---|
| `python -m unittest discover -s tests` | tout passe | **20 tests OK, exit 0** (4 de 45E + 16 registre) |
| `python tools/check_import_boundaries.py src` | exit 0 | **OK, exit 0** |
| `python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad` | **exit 1** | **exit 1** (PASS attendu : capture `research → execution_quarantine`) |

Tests de frontière 45E **toujours verts** ; la fixture de mauvais import échoue toujours
volontairement.

## API `RegistryStore` (résumé)

| Méthode | Rôle |
|---|---|
| `__init__(path)` / `connect()` / `close()` | cycle de vie (FK ON à la connexion) |
| `initialize_schema()` | applique `schema.sql` (idempotent) + insère la version |
| `upsert_source` / `get_source` | source (idempotent PK) |
| `upsert_dataset_snapshot` / `get_dataset_snapshot` | snapshot figé (FK source) |
| `upsert_feature_set` | feature set (idempotent PK, `UNIQUE(name, version)`) |
| `upsert_thesis` / `get_thesis` | thèse (idempotent PK) |
| `upsert_hypothesis` / `get_hypothesis` | hypothèse (FK thèse) |
| `create_experiment` / `get_experiment` | expérience (FK hypothesis/snapshot/feature_set ; config_hash auto) |
| `list_hypotheses_for_thesis` / `list_experiments_for_hypothesis` | requêtes de lineage |

Utils (`models.py`) : `utc_now_iso`, `stable_json_dumps` (ordre stable), `content_hash_text`
(SHA-256), `new_id(prefix)`.

## Garde-fous respectés

- [x] `legacy/` non touché, non tracké.
- [x] Aucune stratégie, aucune donnée OHLCV/FRED/macro réelle, aucun backtest de marché.
- [x] Aucun broker, aucun Alpaca, aucun scheduler, aucun fetch réseau.
- [x] Aucun import research → execution (checker vert).
- [x] SQLite stdlib uniquement, aucune dépendance externe ajoutée.
- [x] Aucune DB permanente committée (DB de test temporaire).

## Recommandation Step 46 — **OHLCV + corporate actions + total-return PIT (design d'abord)**

Avant de fetcher **quoi que ce soit**, Step 46 doit commencer par un **provider decision
report** (no-code data, pur document/décision) :

- Comparer **Alpaca** (paper, feed IEX partiel) vs **Stooq/Yahoo** (gratuit, survivorship
  non garanti) vs **candidats payants survivorship-free** (Norgate/CRSP), avec les **limites
  de chacun** : couverture, profondeur d'historique, ajustements/corporate actions, licence,
  point-in-time, coût.
- Choisir le provider du socle OHLCV et documenter la stratégie d'ajustement (raw +
  corporate actions → total-return PIT-correct, cf ADR-0001).
- **Puis seulement** : ingestion minimale derrière la couche `data`, enregistrée comme
  `source` + `dataset_snapshot` dans le registre 45F, sans stratégie ni feature.

Point de vigilance : ne pas fetcher avant la décision de provider ; ne jamais committer de
DB ; tout dataset entre avec un `known_at` (ADR-0001). **Aucune hypothèse d'edge avant que
le socle données + le moteur soient verts.**
