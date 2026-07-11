# Real Price-Trend Features (Step 59, SPY/QQQ)

_Premières features **réelles** calculées depuis le lake Tiingo validé (Step 58). Famille
`price_trend` uniquement, **SPY/QQQ seulement**. **Aucune classification de régime, aucun signal,
aucun backtest, aucune stratégie, aucun fetch, aucun token.**_

## Où

- `src/trading_lab/features/lake_loader.py` — `load_ohlcv_rows_from_manifest`,
  `rows_to_time_series`, `ensure_quality_audit_allows_features`, `max_known_at_date`.
- `src/trading_lab/features/price_trend.py` — `compute_price_trend_features_for_symbol`,
  `compute_spy_qqq_price_trend_features`, `PriceTrendFeatureResult`.
- `tools/compute_price_trend_features.py` — CLI read-only.

## Features calculées (ids = catalogue Step 48)

- `spy_return_63d`, `qqq_return_63d` — `ln(close[t] / close[t-63])` (log return, calculateur
  `log_return` Step 50).
- `spy_price_above_sma200`, `qqq_price_above_sma200` — `close[t] > SMA200`, **barre courante
  exclue** de la SMA (calculateurs `simple_moving_average` / `price_above_sma`).
- `sma200` et `latest_close` sont conservés en **métadonnées** (pas des feature_ids du catalogue).

## Précondition qualité

`ensure_quality_audit_allows_features` lit `step58_data_quality_audit.json` : autorise
**PASS** ou **WARN**, **refuse FAIL**. (Step 58 = WARN acceptable → OK.)

## Caveat known_at (essentiel)

Le dataset MVP porte `known_at = fetch_time_as_known_at_mvp_non_pit` : toutes les barres ne sont
« connues » qu'à l'heure du fetch. Donc :

- la **date de décision (asof)** par défaut = la **date de fetch** (date max des `known_at`), seule
  date à laquelle les barres sont visibles sous la règle no-lookahead (`known_at <= asof`) ;
- la barre de référence (dernier close) est tracée en métadonnée `reference_bar_date` ;
- chaque `FeatureValue` porte `known_at_policy=fetch_time_as_known_at_mvp_non_pit`,
  `point_in_time_caveat=true`, `source_is_non_pit_mvp=true`.

**Ce sont les premières features réelles, PAS une vérité point-in-time de production.** Un vrai
`known_at` (clôture + délai de publication) ou des vintages restent à faire avant tout backtest
causal.

## No-lookahead

Les calculateurs ne lisent que les barres `known_at <= asof` (`asof_points`). La SMA exclut la
barre courante. Une fenêtre insuffisante lève `InsufficientHistoryError`. Demander un asof
antérieur aux `known_at` ⇒ aucune barre visible ⇒ rejet (testé).

## Artefacts

- Série de `FeatureValue` → JSONL **gitignoré** sous `data/lake/features/price_trend/`.
- `reports/step59_price_trend_feature_latest.json` — **latest/agrégat seulement** (pas de série
  brute, pas de token), committable.
- `reports/step59_price_trend_feature_matrix.csv` — une ligne par feature_id × symbole.

## Garde-fous

Lecture seule du lake ; aucune écriture hors chemins explicites gitignorés + rapports ; aucun
réseau ; aucun token ; **n'importe pas le regime monitor** ; `is_trade_signal=False` partout.
