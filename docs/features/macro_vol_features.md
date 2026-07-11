# Macro / Vol / Liquidity Features (Step 68)

_Calcul des 16 features macro/taux/crédit/liquidité/vol depuis le lake réel (FRED, ALFRED, CBOE).
**Nombres seulement ; aucune interprétation de régime, aucun signal/stratégie/backtest/fetch.**
`macro_vol.py` n'importe pas le regime monitor._

## Où

`src/trading_lab/features/macro_vol.py` — `compute_macro_vol_features(lake_root, output_path)`.

## Features

Rates : `dgs10_level`, `dgs2_level`, `yield_curve_10y_2y` (DGS10−DGS2), `dgs10_change_20d`,
`sofr_level`. Vol : `vix_level`, `vix_change_20d`, `vix_term_structure_slope` (VIX3M/VIX−1).
Liquidity : `net_liquidity_walcl_rrp_tga`, `net_liquidity_change_4w`. Conditions/inflation/credit :
`financial_conditions_nfci`, `breakeven_5y`, `breakeven_5y_change_63d`, `hy_oas_level`,
`hy_oas_change_20d`, `ig_oas_change_20d`.

## Règles

- **Latest par feature** (chacune porte `reference_date`).
- **Changes** : offset positionnel N-obs (20d/63d) ; **net liquidity Δ4w** : différence calendaire
  28 jours (as-of join des composants).
- **net liquidity** : `WALCL($M) − RRP($B)×1000 − TGA($M)` → $M (unités vérifiées par l'audit Step 69).
- **known_at / PIT** : FRED+CBOE non-PIT (`point_in_time_caveat=true`), ALFRED PIT
  (`source_is_pit_vintage=true`, known_at=realtime_start). OAS : `limited_history=true`.
- Composites (curve/slope/net liq) : `asof = min(date des composants)`, as-of join `<= asof`.

## Garde-fous

Lecture seule ; artefact JSONL **gitignoré** ; latest/matrice committés (agrégats). `is_trade_signal`
et `uses_regime_classification` = False. Audit indépendant : Step 69.
