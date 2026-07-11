# Step 61 — Cross-Asset Price / Risk-Appetite Features (8 ETFs)

_Features prix/risk-appetite des ETF fetchés, depuis le lake Tiingo (Step 57R), audit Step 58 =
WARN acceptable. **Préparatoires/numériques uniquement : AUCUN régime, AUCUN signal, AUCUNE
stratégie, AUCUN backtest, AUCUN fetch, AUCUN token.**_

## Source & précondition

- Manifest : `reports/step57_first_tiingo_fetch_manifest.json` (8/8, 1616 lignes/inst.).
- Audit : `reports/step58_data_quality_audit.json` → WARN → autorisé.
- Lecture seule de `data/lake/tiingo/...` (gitignoré).

## asof_date / barre de référence

asof (décision) = **2026-06-09** (= date de fetch, MVP non-PIT). Barre de référence (dernier
close) = **2026-06-08**.

## Features calculées (14) — descriptif, PAS une lecture de marché

| feature_id | famille | valeur | catalogue |
|---|---|---|---|
| spy_return_63d | price_trend | +0.08605014 | oui |
| qqq_return_63d | price_trend | +0.16399786 | oui |
| rsp_return_63d | price_trend | +0.04381484 | supporting |
| hyg_return_63d | price_trend | −0.00788934 | supporting |
| tlt_return_63d | price_trend | −0.05304666 | supporting |
| shy_return_63d | price_trend | −0.01056669 | supporting |
| dbc_return_63d | price_trend | +0.08236414 | supporting |
| qqq_spy_relative_63d | leadership | +0.07794772 | oui |
| rsp_spy_relative_63d | breadth | −0.04223529 | oui |
| hyg_tlt_relative_63d | risk_appetite | +0.04515732 | oui |
| shy_spy_relative_63d | risk_appetite | −0.09661682 | oui |
| commodity_return_63d | inflation | +0.08236414 | oui |
| spy_price_above_sma200 | price_trend | true | oui |
| qqq_price_above_sma200 | price_trend | true | oui |

Cohérence vérifiable : `qqq_spy_relative` = 0.16399786 − 0.08605014 = 0.07794772 ✓ ;
`commodity_return_63d` = `dbc_return_63d` ✓. Matrice : `step61_cross_asset_feature_matrix.csv` ;
latest : `step61_cross_asset_feature_latest.json`.

> ⚠️ Aucune interprétation : pas de « growth leadership », « risk-on », « régime ». Ce sont des
> features numériques préparatoires.

## Caveat known_at

`known_at_policy = fetch_time_as_known_at_mvp_non_pit`, `point_in_time_caveat=true`,
`source_is_non_pit_mvp=true` sur chaque valeur. **Pas une vérité point-in-time de production.**

## Confirmations

✅ no-fetch · ✅ no-token · ✅ **no-regime** (module n'importe pas le monitor) · ✅ no-signal ·
✅ no-strategy · ✅ no-backtest · ✅ `is_trade_signal=false` partout. Calculateurs Step 50,
returns log 63j, SMA200 barre courante exclue, no-lookahead `known_at <= asof`.

## Artefact (gitignoré)

`data/lake/features/cross_asset/step61_cross_asset_features.jsonl` (14 `FeatureValue`) — **non
committé** (`/data/` gitignoré). Seuls latest JSON + matrice CSV committés.

## Garde-fous Git/données

`git status` ne montre que code/tests/docs/reports ; aucune `data/lake/*`, aucun
`*.db/*.sqlite/*.parquet/*.duckdb` ; aucune valeur de token.

## Tests

`python -m unittest discover -s tests` → **463 OK, 7 skipped** (449 → 463, +14). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Recommandation — Step 62

Auditer indépendamment les features Step 61 (comme Step 60) : returns/relatifs recalculés
manuellement (sans `calculators.py`), fenêtres source, source snapshots, no-lookahead.
**Toujours aucune classification de régime.**
