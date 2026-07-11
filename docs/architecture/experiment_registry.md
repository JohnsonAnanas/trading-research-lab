# Experiment Registry

_Step 45F. Le registre minimal du Trading Lab : une couche de **traçabilité/lineage** sur
SQLite (stdlib). Implémente l'ADR-0003
([`studies/07_architecture_decisions/adr_0003_experiment_registry.md`](../../studies/07_architecture_decisions/adr_0003_experiment_registry.md))._

> **Métadonnées uniquement.** Aucune donnée de marché, aucune stratégie, aucun backtest,
> aucune exécution. Il n'existe **volontairement aucune table** order / trade / position /
> broker / execution.

## Où

`src/trading_lab/data/registry/` (sous le package `data` — donc ⊅ `research`, ⊅
`execution_quarantine`, frontière vérifiée par `tools/check_import_boundaries.py`).

- `schema.sql` — schéma versionné (source de vérité).
- `models.py` — dataclasses + utilitaires déterministes.
- `store.py` — `RegistryStore` (API SQLite).

## Tables (11)

| Table | Rôle |
|---|---|
| `schema_migrations` | version du schéma + date d'application |
| `source` | une source de données (ex. FRED, Stooq) + son support point-in-time/révision |
| `dataset_snapshot` | un jeu de données **figé** (versions exactes, `content_hash`, `known_at_policy`) |
| `feature_set` | un ensemble de features versionné (`UNIQUE(name, version)`, `definition_hash`) |
| `thesis` | une idée d'edge + raisonnement a priori + critère de falsification |
| `hypothesis` | un énoncé falsifiable rattaché à une thèse |
| `experiment` | une exécution de recherche reliée à hypothesis + snapshot + feature_set |
| `backtest_run` | un run du moteur (engine_version, cost_model, result_summary) |
| `validation_result` | le verdict d'un gate sur un run |
| `artifact` | une sortie (équity curve, rapport…) avec `content_hash` |
| `decision` | une décision humaine de transition de statut, avec rationale + evidence |

## Statuts (cycle de vie, cf ADR-0003)

`IDEA → DATA_READY → RESEARCH_READY → BACKTESTED → ROBUSTNESS_TESTED → WATCHLIST →
CAPITAL_CANDIDATE` (ou `RETIRED` à tout moment). Les statuts sont stockés en `TEXT` sur
`thesis`/`hypothesis`/`experiment` ; les transitions vers le capital passent par une ligne
`decision` (GO humain tracé).

## Garanties (invariants)

- **`PRAGMA foreign_keys = ON`** sur chaque connexion → les liens (hypothesis→thesis,
  snapshot→source, experiment→hypothesis…) sont **réellement enforced**.
- **Upserts idempotents** sur la clé primaire (`ON CONFLICT(pk) DO UPDATE`) pour `source`,
  `dataset_snapshot`, `feature_set`, `thesis`, `hypothesis` — jamais `INSERT OR REPLACE`
  (qui cascade-delete les enfants).
- **`feature_set` respecte `UNIQUE(name, version)`** : un id différent réutilisant
  (name, version) lève une `IntegrityError`.
- **Dates ISO-8601 UTC**, **JSON sérialisé en TEXT** via `stable_json_dumps` (ordre des clés
  stable → hashable), **hash SHA-256** déterministe (`content_hash_text`).
- **IDs** explicites ou générés (`new_id("prefix")` = uuid4 court).
- **Lineage** : `experiment` référence des **versions exactes** (snapshot + feature_set) →
  reproductibilité (cf [`data_lineage_model`](../../studies/07_architecture_decisions/data_lineage_model.md)).

## Reproductibilité — pas de DB committée

Le registre est **reproductible depuis `schema.sql`**. **Aucun `registry.sqlite` n'est
committé** (il est dans `.gitignore` via `*.sqlite`/`*.db`). Les tests utilisent une DB
**temporaire** (`tempfile.TemporaryDirectory`) détruite en `tearDown`. Pour matérialiser un
registre local :

```python
from trading_lab.data.registry import RegistryStore
store = RegistryStore("registry.sqlite")   # fichier local, non tracké
store.initialize_schema()
```

## Ce que 45F n'est PAS

Pas d'ingestion de données réelles, pas de feature calculée, pas de backtest de marché, pas
de stratégie. Seulement l'**ossature de traçabilité** sur laquelle les steps 46+ (OHLCV,
FRED, features, backtest harness) viendront s'enregistrer.
