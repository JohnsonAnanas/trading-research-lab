# ADR-0002 — Storage & Catalog

_Statut : ACCEPTED (DRAFT_V1) — 2026-06-08. Contexte : 45C a montré les limites du
tout-SQLite-par-phase du legacy (~10 DB fragmentées, whale-shaped, pur Python sans pandas/
pyarrow). 45C R7 : « pas de stack data » = plafond de verre. Décision de [`../04_infrastructure_design/lab_architecture_questions.md`](../04_infrastructure_design/lab_architecture_questions.md) Q2/Q3 tranchée ici._

## Décision retenue

**Lake en couches (parquet, immuable) + catalogue requêtable (DuckDB) + registre de
métadonnées (SQLite/JSON).** Stack data : **pandas/polars + pyarrow** (absents du legacy).

### Architecture cible en couches (medallion adapté)

```
raw/        immuable, brut, hashé      <- jamais réécrit ; ce que la source a renvoyé tel quel
staged/     normalisé                  <- typé, schématisé, dédupliqué ; conserve known_at
curated/    research-ready             <- PIT-correct (ASOF appliqué), prêt pour features
features/   feature store versionné    <- chaque feature : définition + version + lineage
artifacts/  registry                   <- backtests, métriques, rapports, decisions
```

- **raw** : fichiers parquet immuables, partitionnés par source/dataset/date, avec hash de
  contenu. On ne réécrit jamais raw — une re-ingestion crée une nouvelle partition datée.
- **staged** : normalisation/typage, mais **on conserve `known_at`/vintages** (pas de
  collapse latest-only).
- **curated** : application de la logique ASOF (cf ADR-0001) → vues PIT-correctes par `t`.
- **features** : feature store, chaque feature portant `(name, version, definition_hash,
  inputs@version)` — lineage complet (cf [`data_lineage_model.md`](data_lineage_model.md)).
- **artifacts** : résultats d'expériences, indexés par le registre (cf [`adr_0003_experiment_registry.md`](adr_0003_experiment_registry.md)).

### Formats

| Usage | Format | Pourquoi |
|---|---|---|
| Séries temporelles & features (volumineux) | **parquet** | colonnaire, compressé, rapide, immuable, lisible par DuckDB/pandas/polars |
| Requêtage interactif sur le lake | **DuckDB** | SQL sur parquet sans serveur, idéal pour ASOF/joins |
| Catalogue / métadonnées / registre | **SQLite** (ou DuckDB) + JSON | léger, zéro setup, transactionnel pour le registre |
| Petits échanges lisibles | CSV/JSON | rapports, configs |

### Versioning, hashing, lineage, immutabilité

- **Immutabilité** : raw et chaque version de feature sont append-only. Une correction = une
  nouvelle version, jamais un écrasement.
- **Hashing** : chaque fichier raw porte un hash de contenu ; chaque feature un
  `definition_hash`. Un backtest référence des **versions exactes** (reproductibilité).
- **Lineage** : source → raw@hash → staged → curated@asof → feature@version → experiment →
  report. Exigé partout (cf [`data_lineage_model.md`](data_lineage_model.md)).
- **Partitions datées** : `dataset/ingest_date=YYYY-MM-DD/` ; on peut rejouer un état passé.

## Pourquoi SQLite seul (legacy) ne suffit plus

1. **Fragmentation** : le legacy avait ~10 `.db` par phase (phase13/15/16/step72/74…) → pas
   de vue unifiée, données dupliquées, 2 copies du projet.
2. **Pas de colonnaire** : SQLite lignes = lent pour des features sur de gros panels
   (options chains, cross-section de milliers de symboles).
3. **Pas de vintages structurés** : le bitemporel (ADR-0001) se modélise mal en SQLite ad hoc.
4. **Pur Python** : le legacy calculait tout sans pandas/numpy → plafond de verre.
5. **Pas de lineage/versioning** : aucun moyen de figer « les données exactes d'un backtest ».

On **garde** néanmoins les **patterns** salvagés du legacy (45C) : `run_id` isolation,
**idempotent upsert** (clé naturelle), colonne **provenance**, cursor context manager — mais
appliqués au **catalogue/registre**, pas au stockage de masse.

## Alternatives rejetées

| Alternative | Pourquoi rejetée |
|---|---|
| **Tout-SQLite** (legacy) | Voir ci-dessus : fragmenté, non colonnaire, pas de vintages. |
| **Postgres / TimescaleDB** | Sur-dimensionné pour un lab solo single-machine ; setup/maintenance ; à reconsidérer si multi-utilisateur. |
| **CSV partout** | Pas de typage, pas de compression, pas de requêtage, lent. |
| **Cloud data warehouse** (BigQuery/Snowflake) | Coût, latence, dépendance ; inutile à ce stade. |

## Structure de dossiers future (proposée, NON créée)

> Décrite seulement. **On ne crée pas ces dossiers tant qu'ils contiendraient du code** (no-code 45D).

```
lab/                          (futur repo/racine du code — Step 45E)
  data_lake/
    raw/<source>/<dataset>/ingest_date=.../part.parquet
    staged/<dataset>/...
    curated/<dataset>/asof=.../...
    features/<feature>/version=.../...
    artifacts/<experiment_id>/...
  catalog.duckdb              (vues sur le lake)
  registry.sqlite            (registre d'expériences — ADR-0003)
```

Le `studies/` actuel reste la knowledge layer ; le `data_lake/` est une cible à matérialiser
en 45E (cf [`first_build_backlog.md`](first_build_backlog.md)), pas maintenant.
