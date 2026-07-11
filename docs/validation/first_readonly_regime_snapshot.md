# First Read-Only Regime Snapshot (Step 71)

> ⚠️ **NOT A TRADING SIGNAL.** Observation read-only ; seuils **illustratifs, non calibrés** ;
> jamais buy/sell ni allocation ; aucun backtest/stratégie.

## Où

`src/trading_lab/validation/regime_snapshot.py` — `build_readonly_regime_snapshot(panel, asof_date)`.
Prend le **panel Step 70 en argument** (pas d'import de `features`) → frontière propre.

## Logique

- Si `panel.panel_status == BLOCKED` (un audit FAIL) → `BLOCKED_NO_SNAPSHOT`, monitor **non lancé**.
- Sinon → construit le feature_map depuis le panel et lance `MarketRegimeMonitor.classify`
  (Step 49). Si features critiques manquantes → `unknown` / faible confiance.

## Sortie

`primary_regime`, `secondary_regimes`, `confidence`, `severity`, `transition_risk`, `evidence`,
`contradictions`, `missing_features`, `data_caveats`, `explanation`, et les invariants
`is_trade_signal=False`, `uses_strategy=False`, `uses_backtest=False`, `thresholds_illustrative=True`.

## Résultat (2026-06-08, données réelles)

`primary_regime = sideways_choppy`, confidence 0.5, transition_risk 0.0 (aucune signature forte
sous les seuils illustratifs). Détail + lecture descriptive :
`reports/step71_readonly_regime_snapshot_summary.md`.

## Garde-fous

Le monitor ne dit jamais buy/sell ni allocation ; `explain()` rappelle « NOT a trading signal » et
que les seuils sont illustratifs. Read-only sur le lake (via le panel) ; aucun fetch/clé.
