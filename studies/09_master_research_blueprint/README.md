# Master Research Blueprint (Step 47)

_DRAFT_V1 — 2026-06-08. Gros bloc d'étude **avant de reprendre le code**. Définit ce que le
Trading Lab doit devenir : opportunités visées, familles d'edges réelles, données
nécessaires, notions indispensables, approches réalistes vs illusoires, infrastructure cible.
**Aucun code, aucune ingestion, aucun backtest.** Recherche documentaire (web + canon
académique) citée — synthèse exploitable, pas une collection de liens._

## Objet

Step 47 est le **cadre intellectuel directeur** du lab. Il consolide et approfondit (avec
ancrage académique) les fondations 45B/C/D et la décision data 46A-D. Il sert de référence
pour décider *quoi construire* et *quoi éviter* sur les 12 prochains mois.

## Ordre de lecture

1. [`trading_lab_mission.md`](trading_lab_mission.md) — l'ambition.
2. [`financial_knowledge_map.md`](financial_knowledge_map.md) — notions éco/finance à maîtriser.
3. [`edge_taxonomy.md`](edge_taxonomy.md) — les familles d'edges réelles.
4. [`market_regime_framework.md`](market_regime_framework.md) — modèle d'états de marché.
5. [`data_universe_master_map.md`](data_universe_master_map.md) — carte complète des données.
6. [`data_source_research.md`](data_source_research.md) — sources concrètes (gratuit→pro).
7. [`strategy_family_landscape.md`](strategy_family_landscape.md) — terrain des stratégies.
8. [`mathematical_toolkit.md`](mathematical_toolkit.md) — outils maths/stats.
9. [`validation_philosophy.md`](validation_philosophy.md) — comment on valide un edge.
10. [`infrastructure_implications.md`](infrastructure_implications.md) — ce que ça implique pour l'archi.
11. [`research_roadmap_12_months.md`](research_roadmap_12_months.md) — roadmap 6 phases.
12. [`what_not_to_do.md`](what_not_to_do.md) — liste noire méthodologique.
13. [`glossary.md`](glossary.md) — glossaire.

Synthèse : [`../../reports/step47_master_research_blueprint_summary.md`](../../reports/step47_master_research_blueprint_summary.md).
Bibliographie : [`../../reports/step47_research_source_bibliography.md`](../../reports/step47_research_source_bibliography.md).

## Statut

Architecture/recherche only. Ne crée aucune donnée, ne reprend pas le Step 46E. Le code
reprendra (46E+) une fois ce cadre posé.

## Principe directeur

> Chercher des edges **structurels, explicables et testables** sur des **données
> point-in-time**, avec une **validation hostile** (walk-forward, coûts, multiple-testing),
> en acceptant que la plupart des idées doivent mourir. Comprendre *pourquoi* un edge existe
> avant de chercher *qu'il* existe.
