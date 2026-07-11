# Step 80 — Regime Timeline v1 (post unit-fix) + v0 vs v1

> ⚠️ **Read-only. Labels only. AUCUN PnL, rendement forward, signal, stratégie, backtest.**

_Re-run 2020-01-02→2026-06-08 (1616 jours) avec le monitor **corrigé en unités** (OAS en bps,
seuils inchangés)._

## Distribution v0 vs v1 (jours)

| régime | v0 | v1 | Δ |
|---|---|---|---|
| sideways_choppy | 784 | **856** | +72 |
| inflation_commodity | 306 | 307 | +1 |
| broadening_cyclical | 137 | 137 | 0 |
| recession | 137 | 137 | 0 |
| volatility_shock | 73 | 73 | 0 |
| growth_risk_on | 119 | **33** | −86 |
| liquidity_stress | 24 | 26 | +2 |
| unknown | 21 | 21 | 0 |
| **recovery** | **0** | **13** | **+13** |
| rates_stress | 13 | 9 | −4 |
| **credit_stress** | **0** | **2** | **+2** |
| **deleveraging** | **0** | **0** | 0 |
| bubble_euphoria | 2 | 2 | 0 |

- changements de régime : 216 → **201** ; low-confidence : 49.8 % → **54.3 %** ;
  sideways : 48.5 % → **53.0 %**.

## Lecture honnête du changement

- ✅ **credit_stress** (0→2) et **recovery** (0→13) **ne sont plus structurellement impossibles**
  (correction d'unité OAS bps/%, cf Step 79). credit_stress reste **rare** car la fenêtre couverte
  (OAS 2023-06+) n'a **jamais** dépassé 500 bps (max **461 bps**) — pas de blowout crédit sur la
  période, et mars 2023 est **avant** le début des OAS.
- ⚠️ **growth_risk_on chute 119→33** : c'est une **correction**, pas une régression. En v0, la
  condition `hy_oas_level < 300` était **toujours vraie** (données en %, 2.76 < 300) → growth
  sur-déclenché. En bps, la condition devient économiquement réelle (crédit serré < 300 bps).
- ⚠️ **sideways MONTE (48.5→53.0 %)** : les jours retirés à growth retombent en sideways (fallback).
  Donc le fix **améliore la correctness, pas la part de sideways** (réponse honnête à « sideways
  baisse-t-il pour une bonne raison ? » → non).
- **deleveraging** toujours 0 : combinaison stricte (SPY<SMA200 + QQQ −15 % + 40<ΔOAS≤100 bps +
  slope≥0) + drawdown 2022 **hors** couverture OAS.

## Sorties

`step80_regime_timeline_v1.csv` (labels/jour) ; `step80_regime_transition_matrix_v1.csv` ;
diagnostics : `step80_84_diagnostics_v1.json`. **Aucune colonne de performance.**
