# Data Provider Decisions (Step 46A)

_DRAFT_V1 — 2026-06-08. Étude de décision sur le **provider et le design du socle OHLCV +
corporate actions + total-return point-in-time** du Trading Lab. **Aucun fetch, aucune
ingestion, aucune DB, aucune stratégie.** Documents seulement._

## Objet du dossier

Choisir, avant tout code d'ingestion, *quelle source de prix* alimentera le socle P1 et
*comment* on reconstruit un total-return PIT-correct. S'appuie sur les ADR 45D :
- [`../07_architecture_decisions/adr_0001_point_in_time_data_model.md`](../07_architecture_decisions/adr_0001_point_in_time_data_model.md) (bitemporel, `known_at`)
- [`../07_architecture_decisions/adr_0002_storage_and_catalog.md`](../07_architecture_decisions/adr_0002_storage_and_catalog.md) (lake parquet + catalogue)
- [`../07_architecture_decisions/p1_data_foundation_spec.md`](../07_architecture_decisions/p1_data_foundation_spec.md)
- [`../07_architecture_decisions/data_lineage_model.md`](../07_architecture_decisions/data_lineage_model.md)
- [`../../docs/architecture/experiment_registry.md`](../../docs/architecture/experiment_registry.md) (source + dataset_snapshot)

## Décision Step 46A (en bref)

Il y a **deux réponses**, pas une — c'est le cœur de ce step :

| Horizon | Provider | Statut survivorship |
|---|---|---|
| **MVP local (prototypes, ETF macro/cross-asset, liquides)** | **Stooq** (primaire) + **Tiingo** (upgrade peu cher, dividendes/splits séparés) ; Yahoo = cross-check | **NON survivorship-free → étiqueté** |
| **Recherche equity robuste (single-name)** | **Norgate Data** (abordable, survivorship-free, PIT index membership) ; CRSP si affilié ; EODHD/Polygon en alternative cloud | **survivorship-free (payant)** |

Détail : [`ohlcv_provider_decision.md`](ohlcv_provider_decision.md).

## Ce qui est décidé vs non décidé

**Décidé** : la stratégie à deux horizons ; le rejet de certains providers comme source
historique primaire ; la règle total-return (reconstruire depuis raw + actions, sinon
étiqueter `provider_adjusted`) ; le **contrat de données P1** cible.

**Non décidé (volontairement)** : l'achat effectif d'un provider payant (dépend du budget et
du moment où on attaque le single-name) ; le provider intraday ; les sources P3-P4. Le MVP
gratuit (ETF/liquides) suffit pour démarrer **sans** trancher le payant.

## Rappel : no fetch / no ingestion

Ce step ne télécharge **aucune** donnée, ne crée **aucune** DB, n'écrit **aucun** code
d'ingestion. Les seuls fichiers produits sont des docs/CSV/JSON de décision. L'ingestion
réelle (dry-run par défaut) sera le Step 46B, conditionnée par
[`step46B_ingestion_readiness_checklist.md`](step46B_ingestion_readiness_checklist.md).

## Ordre de lecture

1. [`ohlcv_provider_decision.md`](ohlcv_provider_decision.md) — la décision provider.
2. [`provider_comparison_matrix.csv`](provider_comparison_matrix.csv) — comparatif triable.
3. [`corporate_actions_and_total_return_design.md`](corporate_actions_and_total_return_design.md) — reconstruction PIT.
4. [`p1_ohlcv_data_contract.md`](p1_ohlcv_data_contract.md) — le contrat des futures tables.
5. [`provider_risk_register.md`](provider_risk_register.md) — risques + stop/go.
6. [`step46B_ingestion_readiness_checklist.md`](step46B_ingestion_readiness_checklist.md) — conditions avant le 1er fetch.
