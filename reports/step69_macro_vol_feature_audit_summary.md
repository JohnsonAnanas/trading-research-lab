# Step 69 — Independent Macro / Vol Feature Audit

_Audit **indépendant** des 16 features Step 68 : seconde implémentation (loaders + formules
manuelles ; n'importe ni `macro_vol` ni `calculators`). **Aucun régime/signal/stratégie/backtest.**_

## Verdict global : **WARN** (acceptable)

16 features → **5 PASS, 11 WARN, 0 FAIL**. Toutes les valeurs concordent (plus grand delta
**2.1e-07** sur `vix_term_structure_slope`). WARN = caveats non-PIT (FRED/CBOE) + OAS limited_history.

## Recompute manuel vérifié

- `yield_curve_10y_2y = DGS10 − DGS2` ✓
- changes 20d/63d (offset positionnel) ✓
- `vix_term_structure_slope = VIX3M/VIX − 1` ✓
- **net liquidity = WALCL − RRP×1000 − TGA** (vérif unités $M) ✓ ; Δ4w (28j) ✓
- `breakeven_5y_change_63d`, `hy/ig_oas_change_20d` ✓
- lignée (`source_snapshot_id`, `known_at`) présente ; pas de fallback.

Tolérances : niveaux/curve/slope 1e-6, changes 1e-6, net liquidity 1e-2. Détail :
`step69_macro_vol_feature_audit.json` ; recalcul : `step69_macro_vol_manual_recalc.csv`.

## Règles

- **FAIL** sur écart de formule, lignée manquante, ou erreur d'unité net liquidity.
- **WARN** sur FRED non-PIT et OAS historique court.

## Confirmations

✅ audit indépendant (pas d'import macro_vol/calculators/regime) · ✅ no-fetch · ✅ no-key ·
✅ no-regime/signal/stratégie/backtest. **0 FAIL → la couche macro/vol est exploitable (sous
caveats) pour le panel (Step 70).**
