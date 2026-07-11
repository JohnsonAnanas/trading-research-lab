# Step 62 — Independent Audit of Cross-Asset Features

_Audit **indépendant** des 14 features Step 61 via une **seconde implémentation manuelle** (sans
`calculators.py` ni regime monitor). **Aucun fetch, aucun token, aucun régime, aucun signal,
aucune stratégie, aucun backtest.**_

## Verdict global : **WARN** (acceptable)

**14/14 features concordent** avec Step 61 dans la tolérance ; lignée snapshots **OK** ;
no-lookahead **propre**. WARN dû **uniquement** au caveat non-PIT documenté
(`known_at = fetch_time`). **0 FAIL**, 0 PASS strict, 14 WARN.

## Formules manuelles exactes (indépendantes)

- return 63j : `ln(close[ref] / close[ref-63])` (offset positionnel jours de bourse).
- relative : `left_return - right_return`.
- commodity : `commodity_return_63d == dbc_return_63d` (alias vérifié).
- SMA200 : `mean(close[ref-200 : ref])`, **barre courante exclue** ; `above = close[ref] > SMA200`.

## Deltas par feature (manuel vs Step 61)

| feature | famille | delta | tol | statut |
|---|---|---|---|---|
| spy_return_63d | price_trend | 2.5e-09 | 1e-8 | WARN |
| qqq_return_63d | price_trend | 3.5e-10 | 1e-8 | WARN |
| rsp_return_63d | price_trend | **4.3e-09** | 1e-8 | WARN |
| hyg_return_63d | price_trend | 2.8e-10 | 1e-8 | WARN |
| tlt_return_63d | price_trend | 6.2e-10 | 1e-8 | WARN |
| shy_return_63d | price_trend | 4.0e-09 | 1e-8 | WARN |
| dbc_return_63d | price_trend | 2.3e-09 | 1e-8 | WARN |
| qqq_spy_relative_63d | leadership | 2.9e-09 | 1e-8 | WARN |
| rsp_spy_relative_63d | breadth | 3.2e-09 | 1e-8 | WARN |
| hyg_tlt_relative_63d | risk_appetite | 3.4e-10 | 1e-8 | WARN |
| shy_spy_relative_63d | risk_appetite | 3.5e-09 | 1e-8 | WARN |
| commodity_return_63d | inflation | 2.3e-09 | 1e-8 | WARN |
| spy_price_above_sma200 | price_trend | 0 (exact) | exact | WARN |
| qqq_price_above_sma200 | price_trend | 0 (exact) | exact | WARN |

**Plus grand delta absolu : `rsp_return_63d` = 4.27e-09** (≪ 1e-8). Détail :
`step62_cross_asset_feature_audit.json` ; recalcul : `step62_cross_asset_manual_recalc.csv`.

## No-lookahead

**Propre** : 14 `FeatureValue` de l'artefact vérifiées (`known_at <= asof`, `event_time <= asof`,
`known_at >= event_time`, `source_snapshot_id` présent). 0 violation.

## Lignée source

**OK** pour les 14 : `source_snapshot_id` attendu (manifest) == réel. Relatives =
`"<left_snap>+<right_snap>"`, alias commodity = snapshot DBC.

## Caveat known_at

`known_at_policy = fetch_time_as_known_at_mvp_non_pit`, `point_in_time_caveat=true` → **documenté**
(d'où WARN, pas PASS). Pas une vérité point-in-time de production.

## Confirmations

✅ no-fetch · ✅ no-token · ✅ no-regime · ✅ no-signal · ✅ no-strategy · ✅ no-backtest ·
✅ audit **indépendant** (n'importe ni `calculators.py` ni `regime_monitor`, vérifié AST).

## Garde-fous Git/données

`git status` ne montre que code/tests/docs/reports ; aucune `data/lake/*`, aucun
`*.db/*.sqlite/*.parquet/*.duckdb` ; aucune valeur de token.

## Tests

`python -m unittest discover -s tests` → **475 OK, 7 skipped** (463 → 475, +12). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Recommandation — Step 63

Verdict WARN acceptable → commencer la **planification d'acquisition macro/taux/crédit**
(ALFRED/FRED/VIX) : objets de plan de fetch avec caveats PIT/vintage, **sans fetch** et **sans
regime monitor**. ⚠️ Ce step a audité, pas complété les données — on ne touche pas encore aux
séries macro/VIX/crédit ; Step 63 ne fait que **planifier**.
