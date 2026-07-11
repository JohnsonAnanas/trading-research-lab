# Refactor Candidates — bricks worth rewriting cleanly

_DRAFT_V1 — 2026-06-08 (Step 45C). Les briques qui méritent une **réécriture propre** dans
le nouveau lab : utiles, mais à extraire/nettoyer/découpler (pas à copier telles quelles).
Pour chacune : pourquoi réécrire, ce qu'on apprend du legacy, le design cible, la difficulté
et la priorité. Priorité P1 (socle, tôt) → P3 (plus tard)._

---

## RC1. Data ingestion / source adapters — **P1**
- **Pourquoi réécrire** : `market_data_adapter` est hardcodé Alpaca (feed IEX ≈3-5 % du
  volume) ; il faut une interface provider et une couche point-in-time.
- **Du legacy** : provenance real/synthetic, cutoff anti-lookahead 16 min, fallback gracieux,
  fetch/cache séparés, ingest stats anti-troncature (SEC adapter).
- **Design cible** : interface `Provider` (OHLCV, macro, …) pluggable ; chaque ingestion écrit
  des partitions immuables datées avec provenance + `as_of` ; survivorship-free dès le départ.
- **Difficulté** : moyenne. **Priorité : P1** (rien ne se fait sans données propres).

## RC2. Macro / liquidity ingestion (FRED) — **P1**
- **Pourquoi réécrire** : `macro_data`/`liquidity_data` sont **excellents** mais en pur Python
  et couplés au schéma `macro_series_cache` ; le nouveau lab veut vintages ALFRED + per-series lag.
- **Du legacy** : parser FRED robuste (« . » skippés, formats de date), health/gap checks,
  net-liquidity (WALCL−RRP×1000), forward-fill discipliné, no-fabrication, RRP fenêtré (504 FRED).
- **Design cible** : ingestion FRED PIT (ALFRED vintages), catalogue de séries avec lag de
  publication, features dérivées versionnées. **FRED est la donnée P1 du lab.**
- **Difficulté** : faible-moyenne (logique déjà éprouvée). **Priorité : P1.**

## RC3. Backtest framework — **P1**
- **Pourquoi réécrire** : `sweep_runner`/`confirmation`/`event_backtester` sont no-lookahead et
  corrects, mais couplés à `WhaleScoreEngine` et au modèle WhaleEvent, en pur Python, slippage
  trop simple.
- **Du legacy** : **la discipline no-lookahead** (bars<asof, entrée barre suivante, filing_time),
  métriques correctes, grille de sweep, harnais de variantes (resimulate), post-filter overlays.
- **Design cible** : moteur event-driven générique (signal pluggable, pas de WhaleEvent), sur
  pandas/numpy, avec cost model branché (RC8), no-lookahead garanti par construction + tests.
- **Difficulté** : moyenne (la logique est là ; le découplage + réimplémentation data est le travail).
  **Priorité : P1** (c'est le cœur du lab). C'est le **meilleur actif récupérable** du legacy.

## RC4. Validation gates — **P1**
- **Pourquoi réécrire** : les gates (KEEP_VALIDATED/KILL_WF/PAPER_CANDIDATE…) et les seuils
  sont **dupliqués** dans 4-5 fichiers (strategy_costs, regime_lab, slow_multi_asset, longtest)
  — violation DRY.
- **Du legacy** : le vocabulaire de verdict, le walk-forward 3-fold comme filtre dur, le cost
  stress (7/15/25 bps), le multi-période (full/2022/rolling).
- **Design cible** : un module `validation_gates` unique, seuils en config, mappé sur les gates
  du nouveau lab (IDEA→…→CAPITAL_CANDIDATE, cf [`../03_research_protocol/edge_validation_gates.md`](../03_research_protocol/edge_validation_gates.md))
  + correction multiple-testing (Deflated Sharpe) que le legacy n'avait pas.
- **Difficulté** : faible. **Priorité : P1** (transverse à tous les tests).

## RC5. Experiment registry — **P1**
- **Pourquoi réécrire** : le legacy n'a **pas** de registre — il a la convention `stepNN`
  (116 rapports). Impossible de requêter « quelles hypothèses sur tel axe, quel gate ».
- **Du legacy** : la table `runs` + run_id isolation (bon socle d'audit) ; les labels de statut
  du `strategy_registry.csv` (ACTIVE/WATCH/REJECTED/…).
- **Design cible** : registre d'expériences (id, thèse, données@version, params, résultats,
  gate, lineage), requêtable (SQLite/duckdb), remplaçant la prolifération stepNN.
- **Difficulté** : moyenne. **Priorité : P1** (sans lui, on recrée le tas de scripts).

## RC6. Feature store — **P2**
- **Pourquoi réécrire** : les features sont éparpillées (confirmation, regime_lab, macro_overlay)
  avec du forward-fill ad hoc ; pas de définition/version centralisée.
- **Du legacy** : `RegimeFeatures` (momentum/vol/drawdown/trend, no-lookahead), forward-fill
  macro, features dérivées FRED — la **logique** est bonne.
- **Design cible** : feature store versionné — chaque feature a une définition, une version, un
  lineage (donnée@version → feature) ; calcul reproductible ; PIT garanti.
- **Difficulté** : moyenne-élevée. **Priorité : P2** (après data + backtest + PIT).

## RC7. CLI orchestration — **P2**
- **Pourquoi réécrire** : `cli.py` = 4552 lignes monolithiques ; `daily_ops` (1183 l.) couple
  8 sous-étapes à QQQ/GLD/phase16.
- **Du legacy** : 1 entrypoint, handlers fins, orchestrateur avec error-wrapping + classifieur
  de décision finale, compteurs de garde.
- **Design cible** : CLI en **groupes de commandes par couche** (data/research/report), handlers
  minces, orchestrateur paramétré (univers en config), logique métier hors CLI.
- **Difficulté** : moyenne. **Priorité : P2.**

## RC8. Cost model — **P2**
- **Pourquoi réécrire** : `strategy_costs` est propre et réutilisable, mais turnover-proxy only
  (pas d'impact marché/tick) et seuils hardcodés.
- **Du legacy** : `CostModel` (bps : slippage+spread+commission), drag composé, net Sharpe/CAGR/
  Calmar, reclassement de verdict au cost stress.
- **Design cible** : cost model paramétrable branché dans le backtest (RC3), avec extension
  impact/capacité pour les actifs moins liquides ; sensibilité au slippage par défaut.
- **Difficulté** : faible. **Priorité : P2** (branché sur le backtest dès que possible).

## RC9. Report renderer — **P3**
- **Pourquoi réécrire** : rendu markdown éparpillé (sweep_report, experiments/report,
  monitoring/reports) avec colonnes whale.
- **Du legacy** : rapports markdown lisibles, filtrables par run_id, verdicts chiffrés clairs.
- **Design cible** : un renderer unique, colonnes paramétrables, un schéma par type de rapport ;
  intégré au registre d'expériences.
- **Difficulté** : faible. **Priorité : P3.**

## RC10. Monitoring / shadow layer — **P3**
- **Pourquoi réécrire** : `drift_monitor`, `shadow_daily`, `shadow_strategies` ont d'excellents
  patterns (drift, alertes, dispatcher) mais sont couplés QQQ/GLD/phase16, seuils dupliqués.
- **Du legacy** : drift IN_SYNC/DRIFT/BLOCKED, alertes par sévérité, shadow logging sans capital,
  `shadow_monitor` (analytics no-lookahead pur = quasi SALVAGE direct).
- **Design cible** : couche monitoring paramétrée pour le gate SHADOW_CANDIDATE, seuils en
  config, univers pluggable ; `shadow_monitor` récupérable presque tel quel comme lib analytics.
- **Difficulté** : moyenne. **Priorité : P3** (utile seulement quand on aura un candidat à observer).

---

## Ordre de réécriture proposé (pour Step 45D+)

| Vague | Briques | Pourquoi en premier |
|---|---|---|
| **1 (socle)** | RC1 data ingestion, RC2 FRED, RC3 backtest, RC4 gates, RC5 registry | Sans données PIT + moteur + gates + registre, rien de fiable n'est possible |
| **2** | RC6 feature store, RC7 CLI, RC8 cost model | Structure la recherche et la rend reproductible |
| **3** | RC9 report renderer, RC10 monitoring/shadow | Utiles une fois qu'il y a des candidats à valider/observer |

**Note transverse** : aucune de ces réécritures ne commence avant les **méta-décisions
d'infrastructure** (point-in-time, stockage, registre) — cf
[`new_lab_architecture_implications.md`](new_lab_architecture_implications.md). Le legacy
fournit la **logique de référence** ; la réécriture apporte le découplage, la stack data et le PIT.
