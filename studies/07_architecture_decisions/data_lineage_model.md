# Data Lineage Model

_DRAFT_V1 — 2026-06-08. Comment tracer toute donnée de la source au rapport, pour pouvoir
répondre à « d'où vient ce chiffre ? » sur n'importe quel résultat. 45C R/audit : le legacy
avait l'audit `run_id` mais pas le lineage data/feature. On le rend obligatoire._

## La chaîne de lineage

```
source  →  raw file/hash  →  normalized row  →  curated (asof)  →  feature@version  →  experiment  →  report/decision
  │            │                  │                 │                   │                 │              │
 source_id   content_hash      staged_id         asof_policy       definition_hash   experiment_id   artifact_hash
 fetch_url   ingest_time       schema_version    known_at          inputs[]@version  dataset_snapshot run_id
```

Chaque flèche **conserve un pointeur** vers l'étape précédente. Depuis n'importe quel
artefact final, on peut remonter jusqu'à l'octet source.

## Ce qu'on exige à chaque niveau

| Niveau | Identité | Métadonnées obligatoires |
|---|---|---|
| **source** | `source_id` | provider, endpoint/fichier, licence, fetch params |
| **raw** | `content_hash` (du fichier brut) | `source_id`, `ingest_time`, partition, taille, statut (ok/partial) |
| **staged (normalized)** | `staged_id` | `raw@hash`, `schema_version`, règles de normalisation, dédup |
| **curated** | `curated_id` + `asof_policy` | `staged_id`, logique ASOF appliquée, `known_at` préservé |
| **feature** | `feature@version` | `definition_hash`, `inputs[]@version`, `known_at` (= max des inputs) |
| **dataset_snapshot** | `snapshot_id` | liste `datasets[]@version` figés, `content_hash` global |
| **experiment / backtest_run** | `experiment_id`, `run_id` | `dataset_snapshot_id`, `feature_set_id`, `engine@version`, `cost_model@version`, `seed` |
| **artifact / report** | `artifact_hash` | `experiment_id`, type, chemin, `created_at` |
| **decision** | `decision_id` | `experiment_id`, transition de statut, rationale, who, when |

## Règle : hash / source / version partout

- **Hash** : tout fichier raw et toute version de feature portent un hash de contenu. Deux
  ingestions identiques → même hash (déduplication, détection de dérive).
- **Source** : aucune donnée « orpheline » ; chaque ligne trace son `source_id` et son
  `ingest_time`.
- **Version** : features et datasets sont versionnés ; un backtest référence des **versions
  exactes** (jamais « la dernière »).

## Pourquoi

1. **Auditabilité** (objectif 45C) : « ce Sharpe de 1,4 vient de quelles données, quelle
   version de feature, quel cost model ? » → réponse déterministe.
2. **Reproductibilité** : rejouer un `experiment` avec son `dataset_snapshot` donne le même
   résultat (mêmes vintages, mêmes versions).
3. **Détection de bug** : un changement de résultat sans changement de version = signal d'un
   problème (donnée mutée, feature non déterministe).
4. **Anti-lookahead** : le lineage porte `known_at` de bout en bout ; une feature dont un
   input a un `known_at` postérieur à la décision est détectable.

## Exemple concret

```
report "HY-stress equity overlay v1"  (artifact_hash=abcd…)
  └─ experiment EXP-0042 (run_id=r_77)
       ├─ dataset_snapshot SNAP-09 {OHLCV_SPY@v3, FRED_BAMLH0A0HYM2@v7}
       │     ├─ FRED_BAMLH0A0HYM2@v7  ← curated(asof) ← staged ← raw(hash=9f2a…) ← FRED CSV (fetch 2026-06-07)
       │     └─ OHLCV_SPY@v3          ← curated       ← staged ← raw(hash=1c8e…) ← Stooq (fetch 2026-06-07)
       ├─ feature_set {hy_oas_z@v2 (inputs: FRED_BAMLH0A0HYM2@v7), spy_mom@v1 (inputs: OHLCV_SPY@v3)}
       ├─ engine@v1, cost_model@v1, seed=7
       └─ decision (BACKTESTED -> RETIRED, "WF 1/3 folds", Damien, 2026-..)
```

Depuis le rapport, on remonte à chaque octet source et chaque version. **C'est ce lineage,
absent du legacy, qui rend le nouveau lab auditable.**

## Lien avec le reste

- Le lineage est porté par le **registre** ([`adr_0003_experiment_registry.md`](adr_0003_experiment_registry.md))
  et le **lake versionné** ([`adr_0002_storage_and_catalog.md`](adr_0002_storage_and_catalog.md)).
- Il s'appuie sur le **modèle temporel** ([`adr_0001_point_in_time_data_model.md`](adr_0001_point_in_time_data_model.md))
  pour propager `known_at`.
- Il réutilise le pattern **provenance + run_id** salvagé du legacy (45C P2/P8/P10).
