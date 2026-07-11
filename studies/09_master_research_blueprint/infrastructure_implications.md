# Infrastructure Implications

_DRAFT_V1 — 2026-06-08. Ce que cette recherche implique pour l'architecture. Consolide les ADR
45D ([`../07_architecture_decisions/`](../07_architecture_decisions/)) et l'état du code
(45E→46D). Indique ce qui existe déjà vs ce qui reste à bâtir._

## Les briques nécessaires

| Brique | Rôle | Statut |
|---|---|---|
| **Data lake** (raw/staged/curated/features) | stockage immuable, PIT, versionné (parquet) | **partiel** : JSONL+parquet optionnel (46C), couches à matérialiser |
| **Source registry** | catalogue des providers + capacités PIT/survivorship | **fait** (46D : 10 sources) |
| **Experiment registry** | thesis/hypothesis/experiment/run/validation/decision | **fait** (45F, schéma) — à peupler |
| **Feature store** | features versionnées, no-lookahead, lineage | **à bâtir** (Step 48) |
| **Backtest engine** | event-driven no-lookahead + coûts + walk-forward | **à bâtir** (Step 49, salvage legacy) |
| **Validation/gates** | walk-forward, régimes, multiple-testing (Deflated Sharpe) | **à bâtir** |
| **Market regime monitor** | classifier l'état + détecter les transitions (read-only) | **à bâtir** (clé du blueprint) |
| **Research notebooks/scripts** | exploration reproductible, rattachée au registre | **à cadrer** (éviter le tas de scripts) |
| **Reporting** | rapports markdown lisibles, lineage, audit | **partiel** (pattern à généraliser) |
| **Execution quarantine** | paper-only, désactivé par défaut, GO humain | **fait** (45E, isolé) |

## Implications structurantes

1. **Le régime monitor est central.** Le blueprint conclut que *le régime module tout* →
   l'infra doit produire en continu un **vector d'état de marché** (crédit/courbe/vol/liquidité/
   breadth) avec `known_at`, comme socle de tous les overlays. Read-only, jamais exécution.
2. **Feature store versionné obligatoire.** Les edges (VRP, trend, régime) sont des features ;
   chacune porte définition + version + lineage + `known_at` (cf ADR-0002/0003).
3. **Validation industrialisée.** Walk-forward + correction multiple-testing doivent être des
   modules réutilisables (pas réimplémentés par stratégie) — un seul `validation_gates`.
4. **Frontière research/execution maintenue.** La recherche ne déclenche jamais d'ordre ;
   l'exécution reste en quarantaine (déjà en place, vérifiée par le checker d'imports).
5. **Pas de prolifération.** Registre d'expériences au lieu de `stepNN` ; un seul renderer de
   rapport ; notebooks rattachés au registre, pas de scripts one-shot non versionnés.

## Stack data

Adopter pandas/polars + pyarrow + duckdb (déjà déclarés/optionnels). Le lake en parquet
permet le régime monitor et les features sur de gros panels (que le legacy pur-Python ne
pouvait pas).

## Ordre de construction (cf roadmap)

data lake P1 → feature store → backtest engine → validation gates → **regime monitor** →
premiers edges → portfolio/risk → shadow. Détail :
[`research_roadmap_12_months.md`](research_roadmap_12_months.md).
