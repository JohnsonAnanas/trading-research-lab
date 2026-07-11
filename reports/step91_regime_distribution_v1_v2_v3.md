# Step 91 — Regime Monitor v3 (with sector breadth): v1 / v2 / v3

> ⚠️ **Read-only. Labels only. AUCUN PnL, rendement forward, signal, stratégie, backtest.**
> Seuils **illustratifs, non calibrés**.

_v3 = v2 (taxonomy + rates/growth fix) + **sector breadth injected** (broadening breadth-branch,
breadth supports on growth/inflation/recession, dispersion in true-sideways). Rerun 2020-2026._

## Distribution (% des jours)

| régime | v1 | v2 | v3 |
|---|---|---|---|
| **no_clear_signal** | — | 42.3 | **26.6** |
| growth_risk_on | 2.0 | 7.2 | **19.9** |
| inflation_commodity | 19.0 | 17.8 | 19.5 |
| broadening_cyclical | 8.5 | 8.5 | **13.5** |
| recession | 8.5 | 8.1 | 7.1 |
| rates_stress | 0.6 | 5.4 | 4.7 |
| volatility_shock | 4.5 | 4.5 | 4.3 |
| sideways_choppy (vrai range) | 53.0* | 3.0 | 1.7 |
| unknown | 1.3 | 1.3 | 1.3 |
| liquidity_stress | 1.6 | 0.9 | 0.9 |
| recovery | 0.8 | 0.7 | 0.2 |
| credit_stress | 0.1 | 0.1 | 0.1 |
| bubble_euphoria | 0.1 | 0.1 | 0.1 |

\* en v1, « sideways_choppy » était le **fallback fourre-tout** (53 %), pas un vrai range.

- low-confidence : 54.3 % → 53.0 % → **48.0 %** ; changements : 201 → 233 → 287.
- **no_clear_signal : 42.3 % → 26.6 %** (la breadth reclasse ~16 % des jours ambigus).

## Lecture

- ✅ **La breadth réduit l'ambiguïté** : no_clear_signal **42 % → 27 %**. Les jours de rotation
  cyclique nette (cyclicals > defensives + >60 % secteurs positifs) deviennent `broadening_cyclical`
  (8.5 → 13.5 %) ; la confirmation tech (`tech_vs_market`) fait gagner `growth_risk_on` les jours
  de leadership tech (7.2 → 19.9 %).
- ✅ **Confiance améliorée** (low-conf 53 → 48 %).
- ⚠️ Reste **27 % de no_clear_signal** : honnête (jours réellement ambigus + crédit court).
- ⚠️ `recovery` chute (0.7 → 0.2 %) : des jours partent vers growth/broadening (breadth plus
  spécifique).

## Sorties

`step91_regime_timeline_v3.csv`, `step91_regime_transition_matrix_v3.csv`,
`step91_diagnostics_v3.json`. Validation événements : `step91_event_validation_v3.md`.
