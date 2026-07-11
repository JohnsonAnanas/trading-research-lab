# P1 OHLCV Data Contract

_DRAFT_V1 — 2026-06-08. Le **contrat cible** des tables/fichiers du socle OHLCV (à
matérialiser en parquet/curated au Step 46B+, **pas maintenant**). Aligné sur
[`../07_architecture_decisions/canonical_entity_model.md`](../07_architecture_decisions/canonical_entity_model.md)
et l'ADR-0001 (`known_at` partout, bitemporel). Types indicatifs._

> **Invariant** : chaque ligne datée porte `known_at`. Les prix se joignent par
> `instrument_id` (jamais le ticker). Le `raw` est immuable ; les séries ajustées/total-return
> sont des **dérivés versionnés**.

## `instrument_master` (référentiel)

| colonne | type | note |
|---|---|---|
| `instrument_id` | TEXT (PK) | identité **stable** de l'instrument (indépendante du ticker) |
| `issuer_id` | TEXT | émetteur (entreprise / sponsor ETF) |
| `listing_id` | TEXT | cotation (un instrument peut avoir plusieurs listings) |
| `ticker` | TEXT | symbole d'affichage (peut changer / être réutilisé) |
| `exchange` | TEXT | place (MIC) |
| `asset_class` | TEXT | equity / etf / index / … |
| `start_date` | TEXT (ISO) | début de validité du listing |
| `end_date` | TEXT (ISO, nullable) | fin (délisting) — **présent pour les morts** |
| `active_flag` | INTEGER | 1 actif / 0 délisté |
| `source` | TEXT | provider d'origine |
| `known_at` | TEXT (ISO UTC) | quand cette ligne de référentiel est devenue connue |

## `daily_ohlcv_raw` (immuable)

| colonne | type | note |
|---|---|---|
| `instrument_id` | TEXT | jointure stable |
| `date` | TEXT (ISO) | jour de séance |
| `open` `high` `low` `close` | REAL | prix **bruts** (non ajustés) |
| `volume` | REAL | volume brut |
| `currency` | TEXT | devise des prix |
| `source` | TEXT | provider |
| `event_time` | TEXT (ISO UTC) | clôture de séance (monde) |
| `known_at` | TEXT (ISO UTC) | clôture + délai de disponibilité |
| `ingest_time` | TEXT (ISO UTC) | date de récupération |
| `content_hash` | TEXT | hash de la partition/source (lineage) |

Clé logique : `(instrument_id, date, source)`. **Jamais réécrit** ; une correction = nouvelle
version de partition.

## `corporate_action`

| colonne | type | note |
|---|---|---|
| `instrument_id` | TEXT | jointure stable |
| `action_type` | TEXT | split / dividend_cash / spinoff / merger / … |
| `announce_date` | TEXT (ISO) | = `known_at` de l'action (quand connue) |
| `ex_date` | TEXT (ISO) | = `event_time` (effet sur le prix) |
| `record_date` | TEXT (ISO, nullable) | info |
| `payable_date` | TEXT (ISO, nullable) | info |
| `value` | REAL | montant du dividende / ratio du split |
| `adjustment_factor` | REAL | facteur d'ajustement dérivé |
| `source` | TEXT | provider |
| `known_at` | TEXT (ISO UTC) | = announce_date (au plus tôt connu) |
| `ingest_time` | TEXT (ISO UTC) | récupération |

**Règle** : l'ajustement s'applique à `ex_date`, mais n'est « connu » qu'à `announce_date`.

## `daily_total_return` (dérivé, versionné)

| colonne | type | note |
|---|---|---|
| `instrument_id` | TEXT | jointure stable |
| `date` | TEXT (ISO) | jour |
| `total_return_close` | REAL | indice de return reconstruit |
| `return_1d` | REAL | rendement journalier total-return |
| `adjustment_method` | TEXT | ex. `reconstructed_exdate_close` ou `provider_adjusted` (+caveat) |
| `source_snapshot_id` | TEXT | → `dataset_snapshot` (registre 45F) |
| `known_at` | TEXT (ISO UTC) | hérité du max des inputs |
| `feature_version` | TEXT | version de la définition (recalcul déterministe) |

Calcul : cf [`corporate_actions_and_total_return_design.md`](corporate_actions_and_total_return_design.md).
C'est une **feature** au sens ADR-0002/0003 (versionnée, lineage vers raw + corporate_action +
snapshot).

## Enregistrement au registre (45F)

Chaque ingestion produit :
- une ligne **`source`** (provider, point_in_time_support, revision_support, license) ;
- une ligne **`dataset_snapshot`** (dataset_name, asset_universe, start/end, `content_hash`,
  `schema_version`, `known_at_policy`, metadata incluant le statut survivorship et
  `adjustment_method`).

→ reproductibilité + lineage de bout en bout (cf
[`../07_architecture_decisions/data_lineage_model.md`](../07_architecture_decisions/data_lineage_model.md)).

## Hors-périmètre P1

Intraday, options chains, fundamentals, estimates, news (P2-P4 de 45B). On ne contracte ici
que le **daily OHLCV + corporate actions + total-return**.
