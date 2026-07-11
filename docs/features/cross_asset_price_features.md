# Cross-Asset Price / Risk-Appetite Features (Step 61)

_Features prix/risk-appetite des 8 ETF, calculées depuis le lake Tiingo validé. **Préparatoires
et numériques uniquement : AUCUNE classification de régime, AUCUN signal, AUCUNE stratégie, AUCUN
backtest, AUCUN fetch, AUCUN token.**_

> ⚠️ `qqq_spy_relative_63d` ressemble à de la « leadership », mais ce step **ne dit pas**
> « growth leadership », « risk-on » ni « régime ». Ce sont des **nombres**, pas une lecture de
> marché.

## Où

- `src/trading_lab/features/cross_asset.py` — `compute_symbol_return_features`,
  `compute_relative_feature`, `compute_cross_asset_features`, `CrossAssetFeatureResult`.

## Features (14)

| feature_id | famille | formule | catalogue Step 48 ? |
|---|---|---|---|
| `spy_return_63d`, `qqq_return_63d` | price_trend | `ln(close[t]/close[t-63])` | oui |
| `rsp/hyg/tlt/shy/dbc_return_63d` | price_trend | idem | **supporting** (hors catalogue) |
| `qqq_spy_relative_63d` | leadership | `qqq_return_63d - spy_return_63d` | oui |
| `rsp_spy_relative_63d` | breadth | `rsp_return_63d - spy_return_63d` | oui |
| `hyg_tlt_relative_63d` | risk_appetite | `hyg_return_63d - tlt_return_63d` | oui |
| `shy_spy_relative_63d` | risk_appetite | `shy_return_63d - spy_return_63d` | oui |
| `commodity_return_63d` | inflation | `ln(DBC[t]/DBC[t-63])` (= dbc_return_63d) | oui |
| `spy/qqq_price_above_sma200` | price_trend | `close[t] > SMA200` (barre courante exclue) | oui |

Returns = log returns 63 jours de bourse (offset positionnel), calculateurs Step 50. Les returns
ETF-spécifiques hors catalogue sont émis comme **supporting** (`metadata.supporting=true`,
`in_catalogue=false`) — documentés, non validés contre une définition Step 48.

## Caveat known_at

Chaque `FeatureValue` porte `known_at_policy=fetch_time_as_known_at_mvp_non_pit`,
`point_in_time_caveat=true`, `source_is_non_pit_mvp=true`, `is_trade_signal=false`,
`uses_regime_classification=false`. **Pas une vérité point-in-time de production** (known_at =
heure de fetch ; date de décision asof = date de fetch).

## Lignée

Features mono-symbole : `source_snapshot_id` = snapshot du symbole. Relatives : `source_symbols`
+ `source_snapshot_ids` (liste) en metadata, `source_snapshot_id` = `"<left>+<right>"`.

## Artefacts

- `data/lake/features/cross_asset/step61_cross_asset_features.jsonl` (14 `FeatureValue`) —
  **gitignoré**, non committé.
- `reports/step61_cross_asset_feature_latest.json` (latest/agrégat, committable).
- `reports/step61_cross_asset_feature_matrix.csv` (une ligne par feature).

## Garde-fous

Lecture seule du lake ; `ensure_quality_audit_allows_features` refuse un audit FAIL ; **n'importe
pas le regime monitor** ; aucun réseau/token. Audit qualité Step 58 = WARN → autorisé.
