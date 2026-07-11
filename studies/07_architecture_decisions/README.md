# Architecture Decisions (Step 45D)

_DRAFT_V1 — 2026-06-08. Première décision d'architecture du Trading Lab. **Architecture
only — aucun code.** On transforme les leçons de 45B (fondations) et 45C (salvage audit)
en architecture cible : modèle point-in-time, stockage, registre d'expériences, frontière
research/execution, et socle données P1._

## But du dossier

Figer **comment le lab sera construit** avant d'écrire une ligne. Ces décisions sont des
ADR (Architecture Decision Records) : datées, justifiées, avec alternatives rejetées. Elles
s'appuient sur :
- [`../00_foundation/`](../00_foundation/) — vision & principes
- [`../02_data_map/`](../02_data_map/) — carte des données
- [`../03_research_protocol/`](../03_research_protocol/) — protocole, backtest standards, gates
- [`../04_infrastructure_design/`](../04_infrastructure_design/) — questions d'archi & blueprint
- [`../06_legacy_audit/`](../06_legacy_audit/) — ce qu'on récupère / réécrit / abandonne

## Architecture only, no code

Conformément au pivot 45A et aux principes 45B : **rien ne se code avant que ces décisions
soient prises**. Ce dossier ne contient que du markdown + 1 CSV. Aucune structure de code,
aucune DB, aucun fetch.

## Ordre de lecture recommandé

1. [`time_semantics_and_lookahead.md`](time_semantics_and_lookahead.md) — le vocabulaire du temps (socle de tout).
2. [`adr_0001_point_in_time_data_model.md`](adr_0001_point_in_time_data_model.md) — le modèle bitemporel retenu.
3. [`canonical_entity_model.md`](canonical_entity_model.md) — les entités du domaine (instrument ≠ ticker ≠ issuer).
4. [`adr_0002_storage_and_catalog.md`](adr_0002_storage_and_catalog.md) — lake parquet + catalogue DuckDB.
5. [`data_lineage_model.md`](data_lineage_model.md) — la traçabilité source → rapport.
6. [`adr_0003_experiment_registry.md`](adr_0003_experiment_registry.md) — le registre qui remplace stepNN.
7. [`adr_0004_research_execution_boundary.md`](adr_0004_research_execution_boundary.md) — la frontière dure research ║ execution.
8. [`p1_data_foundation_spec.md`](p1_data_foundation_spec.md) + [`p1_data_source_decision_matrix.csv`](p1_data_source_decision_matrix.csv) — le socle données P1.
9. [`first_build_backlog.md`](first_build_backlog.md) — Step 45E/46/47, avec acceptance criteria.

Synthèse exécutive : [`../../reports/step45D_architecture_foundation_summary.md`](../../reports/step45D_architecture_foundation_summary.md).

## Règle d'or

> **Aucune feature n'existe sans `known_at`. Aucune décision à t ne voit ce qui n'était pas
> connu avant t.** Tout le reste de l'architecture sert cette règle.
