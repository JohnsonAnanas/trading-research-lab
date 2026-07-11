# Research Roadmap — 12 Months

_DRAFT_V1 — 2026-06-08. Roadmap en 6 phases, avec priorités et **critères de passage** (gates).
Indicatif (rythme solo, no-rush) ; chaque phase se ferme sur des critères, pas un calendrier
rigide. Version machine : [`../../reports/step47_research_roadmap.json`](../../reports/step47_research_roadmap.json)._

## Phase 1 — Fondations données (≈ mois 1-2)
- **But** : socle P1 PIT (OHLCV total-return reconstruit + macro ALFRED vintages + taux +
  crédit + VIX), enregistré au registre (source + dataset_snapshot), lake parquet.
- **Livrables** : ingestion source-aware (46E), feature store v0, données P1 ingérées (offline
  d'abord, puis fetch contrôlé).
- **Critère de passage** : pour un `t` donné, produire un panel prix total-return PIT-correct +
  macro telles que connues à `t`, avec lineage complet ; tests no-lookahead verts.

## Phase 2 — Compréhension marché (≈ mois 2-4)
- **But** : **market regime monitor** read-only (crédit/courbe/vol/liquidité/breadth) + carte
  des régimes alimentée par données PIT.
- **Livrables** : regime classifier descriptif, vector d'état quotidien, détection de
  transitions, rapports lisibles.
- **Critère de passage** : régimes reproductibles (mêmes données → mêmes labels), perf des
  actifs **par régime** documentée, aucune décision d'exécution.

## Phase 3 — Premiers edges simples (≈ mois 4-6)
- **But** : tester 2-3 hypothèses **prioritaires** (macro trend cross-asset, VRP indices,
  overlay crédit/liquidité) selon le protocole — pas plus.
- **Livrables** : fiches d'hypothèse, backtests in/out conformes aux standards, verdicts.
- **Critère de passage** : ≥1 edge `BACKTEST_CANDIDATE` net de coûts, mécanisme compris ;
  les autres tués proprement et documentés.

## Phase 4 — Validation robuste (≈ mois 6-8)
- **But** : soumettre les survivants à la validation hostile (walk-forward, régimes, stress,
  **multiple-testing / Deflated Sharpe**, capacité).
- **Livrables** : rapports de robustesse, registre d'expériences peuplé.
- **Critère de passage** : ≥1 edge `ROBUSTNESS_CANDIDATE` (walk-forward ≥2/3, stable, corrigé
  multiple-testing) ; sinon retour Phase 3 (nouvelles hypothèses, pas re-tuning).

## Phase 5 — Portfolio / risk (≈ mois 8-10)
- **But** : combiner les edges robustes en portefeuille (vol targeting, corrélations, overlay
  défensif calibré pour ne pas saigner en bull), risk sizing (fraction de Kelly prudente).
- **Livrables** : construction de portefeuille théorique (couche `portfolio`), métriques
  risk-adjusted, tail risk.
- **Critère de passage** : portefeuille théorique robuste par régime, capacité estimée,
  drawdown/tail acceptables.

## Phase 6 — Sandbox paper éventuelle (≈ mois 10-12)
- **But** : **shadow observation** (live, sans capital) 30-60j, puis éventuel paper trading
  (broker paper) sous GO humain — *seulement si* tout le reste a passé.
- **Livrables** : logs shadow, comparaison backtest vs live, dossier de promotion.
- **Critère de passage** : cohérence shadow/backtest ; **décision humaine explicite** pour
  tout passage paper → capital (jamais automatique).

## Règles transverses

- **Aucune hypothèse d'edge avant que les fondations (Phase 1-2) soient solides.**
- **Pas de re-tuning** après un échec de validation — nouvelles hypothèses sur données vierges.
- **Le KILL est le résultat le plus fréquent et le plus sain** (~90 %).
- Priorité absolue : **macro/régime, cross-asset, vol, trend sur instruments liquides** ;
  single-name/payant différé jusqu'à justification.
