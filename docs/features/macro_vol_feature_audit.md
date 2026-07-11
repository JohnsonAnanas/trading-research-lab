# Macro / Vol Feature Audit (Step 69)

_Audit **indépendant** des features Step 68. Seconde implémentation (loaders + formules manuelles)
qui **n'importe ni `macro_vol` ni `calculators` ni le regime monitor**. Read-only, no network._

## Où

`src/trading_lab/features/macro_vol_audit.py` — `audit_macro_vol_features(latest_path, lake_root)`.

## Recompute manuel

`yield_curve = DGS10 − DGS2` ; changes 20d/63d (positionnel) ; `vix slope = VIX3M/VIX − 1` ;
**net liquidity = WALCL − RRP×1000 − TGA** (vérification d'unités $M) + Δ4w (28 j) ; breakeven Δ63d ;
OAS Δ20d. Compare à Step 68, vérifie lignée `source_snapshot_id`/`known_at` et l'absence de fallback.

## Verdict

- **FAIL** : écart de formule (tol niveaux/curve/slope 1e-6, changes 1e-6, net liq 1e-2), lignée
  manquante, erreur d'unité net liquidity.
- **WARN** : FRED/CBOE non-PIT, OAS limited_history.
- **PASS** : propre et PIT.

## Résultat (2026-06-09)

**WARN** (5 PASS, 11 WARN, 0 FAIL ; plus grand delta 2.1e-07). Détail :
`reports/step69_macro_vol_feature_audit_summary.md`.
