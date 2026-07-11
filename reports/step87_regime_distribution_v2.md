# Step 87 — Regime Timeline v2 (taxonomy v1 + rates/growth fix) + v1 vs v2

> ⚠️ **Read-only. Labels only. AUCUN PnL, rendement forward, signal, stratégie, backtest.**

_Rerun 2020-2026 (1616 jours) avec : `no_clear_signal` séparé du vrai `sideways_choppy` (Step 85),
rates_stress = dérive persistante (20j>0.35 **OU** 63j>0.6), growth = bande de vol (VIX<20). Pas de
breadth encore (Step 91)._

## Distribution v1 vs v2 (jours / %)

| régime | v1 | v2 | commentaire |
|---|---|---|---|
| **no_clear_signal** | — | **683 (42.3 %)** | NOUVEAU : « le monitor ne sait pas » |
| **sideways_choppy** | 856 (53.0 %) | **49 (3.0 %)** | vrai range (evidence positive) |
| inflation_commodity | 307 (19.0) | 287 (17.8) | |
| broadening_cyclical | 137 (8.5) | 137 (8.5) | |
| recession | 137 (8.5) | 131 (8.1) | |
| **growth_risk_on** | 33 (2.0) | **117 (7.2)** | bande vol VIX<20 |
| **rates_stress** | 9 (0.6) | **87 (5.4)** | dérive persistante (2022) |
| volatility_shock | 73 (4.5) | 73 (4.5) | |
| liquidity_stress | 26 (1.6) | 15 (0.9) | |
| recovery | 13 (0.8) | 12 (0.7) | |
| credit_stress | 2 (0.1) | 2 (0.1) | |
| bubble_euphoria | 2 (0.1) | 2 (0.1) | |
| unknown | 21 (1.3) | 21 (1.3) | |

- changements : 201 → **233** ; low-confidence : 54.3 % → **53.0 %**.

## Lecture

- ✅ **La séparation clarifie tout** : l'ancien « sideways 53 % » était en réalité **42.3 %
  d'absence de signal** (`no_clear_signal`) + seulement **3.0 % de vrai range**. Le monitor
  reconnaît désormais honnêtement quand il **ne sait pas** vs quand c'est un **range réel**.
- ✅ **rates_stress 0.6 → 5.4 %** : la dérive persistante (63j) capte enfin la montée **graduelle**
  des taux 2022 que le seuil 0.5pp/20j ratait.
- ✅ **growth_risk_on 2.0 → 7.2 %** : la bande VIX<20 (au lieu de <15 rigide) inclut les marchés
  haussiers calmes-modérés.
- ⚠️ Reste **42 % de no_clear_signal** : la breadth sectorielle (Step 88-91) doit en reclasser une
  partie (rotation cyclique/défensive).

## Sorties

`step87_regime_timeline_v2.csv` ; diagnostics : `step87_diagnostics_v2.json`. Comparaison finale
v1/v2/v3 en Step 91.
