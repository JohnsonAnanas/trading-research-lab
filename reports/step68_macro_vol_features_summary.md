# Step 68 — Macro / Vol / Liquidity Feature Computation

_16 features macro/taux/crédit/liquidité/vol calculées depuis le lake réel. **Nombres seulement :
aucun régime, aucun signal, aucune stratégie, aucun backtest, aucun fetch.**_

## Valeurs réelles (latest)

| feature | valeur | ref date | source | caveat |
|---|---|---|---|---|
| dgs10_level | 4.55 | 2026-06-05 | fred | non-PIT |
| dgs2_level | 4.17 | 2026-06-05 | fred | non-PIT |
| yield_curve_10y_2y | **+0.38** | 2026-06-05 | fred | non-PIT |
| dgs10_change_20d | +0.14 | 2026-06-05 | fred | non-PIT |
| sofr_level | 3.63 | 2026-06-05 | fred | non-PIT |
| vix_level | 18.92 | 2026-06-08 | cboe | non-PIT |
| vix_change_20d | +0.54 | 2026-06-08 | cboe | non-PIT |
| vix_term_structure_slope | **+0.0988** | 2026-06-08 | cboe | non-PIT (contango) |
| net_liquidity_walcl_rrp_tga | 5 833 720 ($M) | 2026-06-03 | alfred | **PIT** |
| net_liquidity_change_4w | +3 609 ($M) | 2026-06-03 | alfred | **PIT** |
| financial_conditions_nfci | -0.494 | 2026-05-29 | alfred | **PIT** |
| breakeven_5y | 2.47 | 2026-06-08 | alfred | **PIT** |
| breakeven_5y_change_63d | -0.06 | 2026-06-08 | alfred | **PIT** |
| hy_oas_level | 2.76 | 2026-06-05 | alfred | **PIT** + limited_history (~3y) |
| hy_oas_change_20d | -0.03 | 2026-06-05 | alfred | **PIT** + limited_history |
| ig_oas_change_20d | -0.04 | 2026-06-05 | alfred | **PIT** + limited_history |

> ⚠️ Mesures de features uniquement — **aucune interprétation de régime/marché** ici.

## Règles / provenance

- **Date latest** par feature (chaque feature porte sa `reference_date`).
- `known_at` préservé ; **FRED & CBOE = non-PIT** (known_at = fetch/EOD MVP), **ALFRED = PIT**
  (known_at = realtime_start vintage).
- **net liquidity** : `WALCL($M) − RRP($B)×1000 − TGA($M)`, tout en **$M** (unités vérifiées).
- **OAS crédit** : `limited_history=true` (~3 ans, cf Step 67).
- Pas de fallback ; pas d'import du regime monitor.

## Artefact / rapports

JSONL gitignoré : `data/lake/features/macro_vol/step68_macro_vol_features.jsonl`. Latest :
`step68_macro_vol_feature_latest.json` ; matrice : `step68_macro_vol_feature_matrix.csv`.

## Tests

566 → **591 tests OK, 7 skipped** (pack 68-72). Import-boundary src=0/bad=1.
