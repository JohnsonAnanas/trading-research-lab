# Step 96 — Regime Monitor v4 (early_cycle_reflation + credit proxy): v3 vs v4

> ⚠️ **Read-only. Labels only. AUCUN PnL, signal, stratégie, backtest.** Seuils illustratifs.

_v4 = v3 + régime `early_cycle_reflation` (crédit-bénin via **proxy** `hyg_drawdown`, dispo 2020+) +
features proxy crédit dans le panel. Rerun 2020-2026._

## Distribution v3 vs v4 (% des jours)

| régime | v3 | v4 |
|---|---|---|
| no_clear_signal | 26.6 | **24.1** |
| growth_risk_on | 19.9 | 19.9 |
| inflation_commodity | 19.5 | 18.4 |
| broadening_cyclical | 13.5 | 13.5 |
| recession | 7.1 | 7.1 |
| rates_stress | 4.7 | 4.7 |
| volatility_shock | 4.3 | 4.3 |
| **early_cycle_reflation** | — | **3.5** |
| sideways_choppy | 1.7 | 1.7 |
| unknown | 1.3 | 1.3 |
| liquidity_stress | 0.9 | 0.9 |
| recovery | 0.2 | 0.2 |
| credit_stress | 0.1 | 0.1 |
| bubble_euphoria | 0.1 | 0.1 |

- no_clear_signal : 26.6 % → **24.1 %** ; low-confidence : 48.0 % → 48.0 %.

## early_cycle_reflation — où ?

**57 jours**, concentrés **en 2021 (40 jours)** + 2022 (9), 2020 (4), 2025 (4). C'est exactement la
phase visée : la **reprise post-creux du début 2021** (cycliques en tête, taux montant d'une base
basse ~1 %, crédit bénin via proxy, vol modérée).

## Event validation v4

| épisode | v4 dominant / top-2 | statut |
|---|---|---|
| COVID 2020 | volatility_shock / no_clear | ✅ plausible |
| recovery 2020-2021 | inflation_commodity / no_clear | ⚠️ review (voir ci-dessous) |
| inflation/rates 2022 | inflation_commodity / recession | ✅ plausible |
| banking 2023 | no_clear / recession | ⚠️ review (data OAS) |
| AI/growth 2023-2024 | no_clear / growth_risk_on | ✅ plausible |
| recent 2025-2026 | growth_risk_on / no_clear | open |

## Reflation 2021 : « mieux décrit » — explication

La fenêtre pré-déclarée **recovery 2020-2021** (18 mois) reste **dominée par `inflation_commodity`**
car H2-2021 fut une **inflation franche** (breakevens en forte hausse, commodities dominantes). Mais
le monitor **distingue désormais la sous-phase early-cycle** : **40 jours de `early_cycle_reflation`
en 2021**, concentrés au **début 2021** (reflation post-vaccin : rotation cyclique, taux montant
d'une base basse, crédit sain). Donc **2021 est mieux décrit** — séquence **reflation (début) →
inflation (H2)** — même si l'agrégat 18 mois reste « inflation ». C'est économiquement correct, pas
un échec.

Sorties : `step96_regime_timeline_v4.csv`, `step96_regime_transition_matrix_v4.csv`,
`step96_diagnostics_v4.json`.
