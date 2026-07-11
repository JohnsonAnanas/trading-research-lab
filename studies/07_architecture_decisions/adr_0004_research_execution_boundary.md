# ADR-0004 — Research / Execution Boundary

_Statut : ACCEPTED (DRAFT_V1) — 2026-06-08. Contexte : 45C R3 (« mélange research/execution »)
— dans le legacy, `paper_trader.run_once()` appelait le signal engine inline et `cli.py`
couplait tout. La séparation tenait par discipline. On la rend **structurelle**._

## Décision retenue

**Frontière dure entre research et execution**, matérialisée par des **packages séparés**
avec des règles de dépendance unidirectionnelles. L'exécution est **isolée, désactivée par
défaut, et impossible sans GO humain explicite**.

## Packages conceptuels

```
knowledge ──▶ data ──▶ features ──▶ research ──▶ validation ──▶ portfolio ──╮
                                                                            ║ (MUR DUR)
                                                          execution_quarantine ◀── (GO humain only)
reporting  ◀── (lit toutes les couches, n'écrit que des rapports)
```

| Package | Rôle | Peut importer | NE PEUT PAS importer |
|---|---|---|---|
| **knowledge** | `studies/` : vision, principes, thèses | rien (docs) | — |
| **data** | ingestion PIT, lake, catalogue | — | features/research/execution |
| **features** | feature store versionné | data | research/execution |
| **research** | hypothèses, backtests, expériences | data, features | **execution_quarantine, broker, réseau ordre** |
| **validation** | gates, walk-forward, robustesse | research outputs | execution |
| **portfolio** | construction de portefeuille cible (allocations) | validation | execution direct (produit des cibles, pas des ordres) |
| **execution_quarantine** | traduction cible→ordre paper, broker | portfolio (cibles), config | — |
| **reporting** | rapports markdown, lineage | toutes (lecture) | écrit seulement des rapports |

**Règle de dépendance clé :** `research` n'importe **jamais** `execution_quarantine` ni aucun
client broker ni aucun chemin réseau d'ordre. Une violation de cette règle est un **bug
d'architecture**, détectable statiquement (lint d'imports).

## Ce qui est autorisé dans `research`

- Lire des données curated/PIT et des features versionnées.
- Lancer des backtests (no-lookahead, coûts, walk-forward).
- Écrire des expériences/artifacts dans le registre.
- Produire des **allocations cibles** et des **logs shadow** (observation sans capital).
- Tout est **read-only par défaut** ; les écritures (registre, lake features) sont explicites.

## Ce qui est interdit hors `execution_quarantine`

- Tout import d'un client broker (Alpaca, etc.).
- Tout envoi d'ordre, toute connexion à un endpoint de trading.
- Toute écriture dans des tables `orders`/`positions` (réservées à l'exécution).
- Tout chemin qui transforme un résultat de recherche en ordre **sans** passer par le gate
  humain.

## `execution_quarantine` — propriétés

- **Désactivé par défaut.** Le package existe mais ne fait rien sans activation explicite.
- **Paper-only fortress** (45C P1, SALVAGE de `alpaca_client`/`config`) : crash si endpoint
  ≠ paper, `LIVE` non implémenté, `DRY_RUN` par défaut.
- **Chaîne de validators** (45C P13, SALVAGE de `paper_track`) : whitelist + cap + univers +
  fraîcheur + pas d'ordre ouvert, chacun renvoyant une raison.
- **Compteurs de garde** (45C P10) : alerte si une opération research touche une table d'exécution.
- **GO humain** (45C P12) : aucune promotion automatique ; chaque passage de gate vers le
  capital est une `decision` tracée dans le registre.

## Conditions minimales pour qu'une idée approche un jour l'exécution

Une idée ne peut atteindre `execution_quarantine` (même paper) que si **toutes** les
conditions sont remplies (cf [`adr_0003_experiment_registry.md`](adr_0003_experiment_registry.md) statuts et
[`../03_research_protocol/edge_validation_gates.md`](../03_research_protocol/edge_validation_gates.md)) :

1. Une **thèse avec mécanisme** explicite (pas une corrélation).
2. Backtest **net de coûts** positif vs benchmark, in **ET** out-of-sample.
3. **ROBUSTNESS_TESTED** : walk-forward ≥2/3 folds, splits de régime, stabilité des paramètres,
   correction multiple-testing.
4. **WATCHLIST** : 30-60 jours de shadow observation cohérents avec le backtest.
5. Une **decision humaine** explicite (Damien) inscrite au registre, avec plan de scaling et
   de kill.

Tant que ces conditions ne sont pas réunies, l'exécution reste **physiquement inatteignable**.

## Pourquoi / alternatives rejetées

- **Pourquoi des packages séparés** : la séparation par convention (legacy) a tenu mais
  reste fragile ; la séparation par **frontière de dépendance** la rend non négociable et
  vérifiable.
- **Rejeté — un seul package avec flags** (legacy) : un flag peut être contourné ; un import
  interdit est structurel.
- **Rejeté — exécution dans le même process que la recherche** : risque qu'un bug de recherche
  déclenche un ordre. La quarantaine isole le seul chemin vers le broker.
