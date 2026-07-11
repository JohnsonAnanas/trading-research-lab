# Step 70 — Unified Latest Feature Panel

_Assemblage des features prix/cross-asset (Step 61) et macro/vol (Step 68) en **un panel
read-only**, avec statut d'audit (Steps 62/69) et caveats par feature. **Aucune interprétation,
aucun régime, aucun signal, aucune stratégie, aucun backtest.**_

## Statut du panel : **WARN** (exploitable read-only)

- **30 features** (14 prix/cross-asset + 16 macro/vol).
- Audits : price_cross_asset = **WARN** (Step 62), macro_vol = **WARN** (Step 69).
- **0 FAIL** → le panel n'est pas BLOCKED → le snapshot de régime read-only est autorisé (Step 71).

Statut = `BLOCKED` si un audit FAIL ; `WARN` si caveats sans FAIL ; `READY_READ_ONLY` si propre.
Ici **WARN** (caveats partout : known_at non-PIT pour prix/FRED/CBOE, limited_history OAS).

## Contenu

Chaque feature porte : `value`, `group` (price_cross_asset | macro_vol), `family`/source,
`audit_status`, `caveats`. JSON : `step70_latest_feature_panel.json` ; matrice :
`step70_latest_feature_panel_matrix.csv`.

## Caveats transverses

- Prix (Tiingo) + FRED + CBOE : `known_at = fetch_time` (non-PIT MVP).
- ALFRED (net liquidity, NFCI, breakeven, OAS) : PIT vintage.
- OAS crédit : historique ~3 ans (limited).
- Returns ETF non-catalogue (rsp/hyg/tlt/shy/dbc) : supporting features.

## Confirmations

✅ no-interpretation · ✅ no-regime · ✅ no-signal · ✅ no-strategy · ✅ no-backtest.
