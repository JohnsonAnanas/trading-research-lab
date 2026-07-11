# Step 75 — Regime Timeline & Distribution (Read-Only)

> ⚠️ **Labels uniquement. AUCUN PnL, AUCUN rendement forward, AUCUN signal, AUCUNE stratégie,
> AUCUN backtest.** Seuils du monitor **illustratifs, non calibrés**.

_Monitor v0 appliqué à chaque jour du panel historique (1616 jours, 2020→2026)._

## Distribution des régimes primaires (2020-2026)

| régime | jours | % |
|---|---|---|
| sideways_choppy | 784 | **48.5** |
| inflation_commodity | 306 | 18.9 |
| broadening_cyclical | 137 | 8.5 |
| recession | 137 | 8.5 |
| growth_risk_on | 119 | 7.4 |
| volatility_shock | 73 | 4.5 |
| liquidity_stress | 24 | 1.5 |
| unknown | 21 | 1.3 |
| rates_stress | 13 | 0.8 |
| bubble_euphoria | 2 | 0.1 |
| **credit_stress** | **0** | 0.0 |
| **deleveraging** | **0** | 0.0 |
| **recovery** | **0** | 0.0 |

- **216 changements de régime** jour-sur-jour (taux 13.4 %) → whipsaw modéré.
- `confidence < 0.6` sur **49.8 %** des jours (≈ les jours sideways).
- **3 régimes jamais déclenchés** : credit_stress, deleveraging, recovery (cf diagnostics Step 77).

## Lecture (descriptive)

Le monitor v0 passe **~la moitié du temps en `sideways_choppy`** (aucune signature directionnelle
forte sous les seuils illustratifs), avec `inflation_commodity` comme 2ᵉ régime (reflation
2021-2022). Il **capte le choc de volatilité COVID** (cf Step 76) mais **rate** certains épisodes
(taux 2022, stress crédit 2023) — voir validation événements (Step 76) et diagnostics (Step 77).

## Sorties

`step75_regime_timeline.csv` (1 ligne/jour) ; `step75_regime_transition_matrix.csv` ;
diagnostics machine : `step75_77_diagnostics.json`. **Aucune colonne de performance/rendement.**
