# Future System Blueprint

_DRAFT_V1 — 2026-06-08. Architecture **conceptuelle** en couches du futur lab. On décrit,
on ne code pas. Chaque couche : rôle, entrées/sorties, et ce que le legacy avait
(réutilisable ou à refondre — détail en Step 45C). Les questions ouvertes sont dans
[`lab_architecture_questions.md`](lab_architecture_questions.md)._

## Vue d'ensemble (flux descendant)

```
┌─────────────────────────────────────────────────────────────┐
│ 1. KNOWLEDGE LAYER   (studies/ — pourquoi & comment)         │
├─────────────────────────────────────────────────────────────┤
│ 2. DATA LAYER        (ingestion, point-in-time, catalogue)   │
├─────────────────────────────────────────────────────────────┤
│ 3. FEATURE LAYER     (transformations, signaux bruts)        │
├─────────────────────────────────────────────────────────────┤
│ 4. THESIS LAYER      (hypothèses falsifiables + mécanismes)  │
├─────────────────────────────────────────────────────────────┤
│ 5. EXPERIMENT LAYER  (registre, params, versions)            │
├─────────────────────────────────────────────────────────────┤
│ 6. BACKTEST LAYER    (moteur event-driven, coûts, slippage)  │
├─────────────────────────────────────────────────────────────┤
│ 7. VALIDATION LAYER  (walk-forward, régimes, gates)          │
├─────────────────────────────────────────────────────────────┤
│ 8. MONITORING LAYER  (shadow logging, drift, fraîcheur)      │
├─────────────────────────────────────────────────────────────┤
│ 9. EXECUTION LAYER   (FUTUR — paper d'abord, jamais auto)    │
├─────────────────────────────────────────────────────────────┤
│ 10. REPORTING LAYER  (rapports markdown, lineage, audit)     │
└─────────────────────────────────────────────────────────────┘
```

Principe : **chaque couche ne dépend que des couches au-dessus d'elle**, et la frontière
entre 8 (monitoring) et 9 (execution) est **dure** — la recherche ne déclenche jamais
d'ordre.

---

## 1. Knowledge layer
- **Rôle** : la pensée — vision, principes, mécaniques de marché, carte des données. C'est
  `studies/`, déjà en place (Step 45B).
- **Sortie** : oriente *où* chercher et *comment* tester.
- **Legacy** : quasi inexistant (les docs `stepNN` étaient des comptes-rendus, pas une base
  de connaissance structurée). **Nouveauté du lab.**

## 2. Data layer
- **Rôle** : ingérer, normaliser, stocker **point-in-time** avec provenance ; cataloguer.
- **Entrées** : sources de [`../02_data_map/data_source_map.md`](../02_data_map/data_source_map.md) (P1 d'abord : OHLCV, FRED, taux).
- **Sorties** : datasets versionnés, immuables, datés `as_of`.
- **Legacy** : adapters SEC Form4/13F, market data, mock ; cache de barres (`bars-cache`).
  **Réutilisable partiellement** (les adapters), mais le modèle point-in-time est à
  reconstruire proprement.

## 3. Feature layer
- **Rôle** : transformer la donnée brute en features/signaux (returns, vol, momentum,
  spreads, z-scores…), de façon **reproductible et versionnée**.
- **Entrées** : data layer.
- **Sorties** : features avec définition + version + lineage.
- **Legacy** : scoring (`whale_score`, `signal_engine`, `regime_filter`) — logique de
  features réelle mais couplée à la thèse whale. À **découpler** : features ≠ thèse.

## 4. Thesis layer
- **Rôle** : héberger les hypothèses falsifiables (template), leur mécanisme, leur règle
  d'invalidation, leur statut de gate.
- **Entrées** : knowledge + feature layers.
- **Sorties** : fiches de thèse traçables (cf [`../03_research_protocol/hypothesis_protocol.md`](../03_research_protocol/hypothesis_protocol.md)).
- **Legacy** : `docs/step-12-0-alpha-hypothesis-backlog.md` existait — bonne intention,
  mais pas de structure formelle. À formaliser.

## 5. Experiment layer
- **Rôle** : registre des expériences — id, thèse, données@version, params, résultats,
  gate. Permet de comparer et de ne pas re-tester une impasse.
- **Entrées** : thesis layer + design de test.
- **Sorties** : runs reproductibles, indexés.
- **Legacy** : convention `stepNN_*` (116 reports !) — a explosé. **À remplacer par un
  vrai registre** (cf Q8).

## 6. Backtest layer
- **Rôle** : moteur event-driven sans lookahead, avec coûts/slippage/liquidité.
- **Entrées** : features + params d'expérience + données PIT.
- **Sorties** : P&L, métriques, attribution.
- **Legacy** : `backtest/event_backtester`, `slippage`, `metrics`, resimulate engine,
  fast experiment runner. **Cœur le plus réutilisable** — à auditer (45C) pour vérifier
  no-lookahead et qualité des coûts.

## 7. Validation layer
- **Rôle** : appliquer les gates — in/out-of-sample, walk-forward, régimes, multiple
  testing, stabilité.
- **Entrées** : sorties backtest.
- **Sorties** : verdict de gate (`ROBUSTNESS_CANDIDATE` / `KILL_WF` / …).
- **Legacy** : walk-forward + hard validation existaient (steps 15.5, 16.3, 17.3) et
  fonctionnaient bien (filtre dur 7/10). **Réutilisable conceptuellement.**

## 8. Monitoring layer
- **Rôle** : shadow logging live, drift monitor, fraîcheur des données, alertes.
- **Entrées** : décisions live (sans capital) + données fraîches.
- **Sorties** : logs shadow, alertes de divergence/drift.
- **Legacy** : très développé (shadow allocations, drift monitor, daily-ops, candidate
  watch). **Brique mature** — mais attention à la leçon « cache-bars avant shadow sinon
  allocation figée ».

## 9. Execution layer (FUTUR)
- **Rôle** : exécution **paper d'abord** (broker paper), jamais déclenchée par la
  recherche, jamais automatique vers le capital.
- **Entrées** : candidat ayant passé SHADOW/PAPER gate + décision humaine.
- **Sorties** : ordres paper, journal d'exécution.
- **Legacy** : `execution/` (alpaca_client paper-only, order_manager, paper_trader) avec
  garde-fous forts (paper-only forcé, DRY_RUN, kill switch). **Garde-fous excellents à
  conserver.** Mais ne pas activer avant validation.

## 10. Reporting layer
- **Rôle** : rapports markdown lisibles, lineage, audit d'un signal.
- **Entrées** : toutes les couches.
- **Sorties** : `reports/*.md` versionnés, traçables.
- **Legacy** : `monitoring/reports`, génération markdown — **bonne pratique à garder**
  (les verdicts chiffrés étaient clairs et utiles).

---

## Ce qui change vs le legacy (résumé)

| Aspect | Legacy | Lab visé |
|---|---|---|
| Knowledge layer | absent | central (studies/) |
| Point-in-time | partiel/implicite | explicite, bitemporel |
| Expériences | convention `stepNN` (116 rapports) | registre indexé |
| Couplage features/thèse | fort (whale) | découplé |
| Copies du projet | 2 (dispersion) | 1, frontières nettes |
| Execution | paper-only excellent | conservé, gelé jusqu'à validation |

> **Garde-fou de conception** : ce blueprint n'autorise **aucun code** tant que les
> méta-décisions de [`lab_architecture_questions.md`](lab_architecture_questions.md)
> (surtout point-in-time, stockage/versioning, registre) ne sont pas tranchées. Le Step
> 45C (Legacy Code Salvage Audit) décidera quelles briques legacy (backtest, execution
> guards, adapters) sont récupérées dans cette architecture.
