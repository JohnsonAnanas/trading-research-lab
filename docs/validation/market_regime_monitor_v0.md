# Market Regime Monitor v0 (synthetic-only)

_Step 49. Classifieur d'état de marché **read-only**, **rule-based**, sur des `FeatureValue`
**synthétiques**. **Aucune donnée réelle, aucun réseau, aucun signal de trading.** Les seuils
sont **illustratifs, non calibrés** ; aucune optimisation. Le monitor **ne parle jamais du marché
courant réel**._

## Où

- `src/trading_lab/validation/regime_states.py` — 12 régimes + `unknown`, `RegimeState`,
  `RegimeClassification`.
- `src/trading_lab/validation/regime_monitor.py` — `MarketRegimeMonitor` (règles, scoring,
  transition, explain).
- `src/trading_lab/validation/regime_scenarios.py` — 13 scénarios synthétiques.

## Les 13 régimes

`growth_risk_on, broadening_cyclical, inflation_commodity, rates_stress, credit_stress,
liquidity_stress, volatility_shock, recession, recovery, sideways_choppy, bubble_euphoria,
deleveraging, unknown`. Dérivés de
[`../../studies/09_master_research_blueprint/market_regime_framework.md`](../../studies/09_master_research_blueprint/market_regime_framework.md).
Spéc : [`../../reports/step49_regime_state_spec.csv`](../../reports/step49_regime_state_spec.csv).

## Logique de classification

- **11 régimes actifs** sont scorés. Chacun a **une signature** (poids 3) + 1-3 conditions de
  **support** (poids 1).
- Un régime n'est retenu que si sa **signature se déclenche** (score ≥ 3).
- Sinon → **`sideways_choppy`** (aucun signal directionnel).
- Si **< 10 features requises présentes** → **`unknown`** (le monitor s'abstient).
- `confidence = score / max_possible` ; `transition_risk` = part des précurseurs actifs
  (HY OAS Δ, VIX Δ, courbe < 0, net liquidity < 0, VIX backwardation).

`RegimeClassification` : `asof_date, primary_regime, secondary_regimes, confidence, severity,
transition_risk, evidence, contradictions, missing_features, warnings, is_trade_signal=False`.

## API

`MarketRegimeMonitor` : `classify(feature_values, asof_date)`, `score_regimes(feature_map)`,
`detect_transition_risk(feature_map)`, `explain(classification)`, `required_features()`.

## Garde-fous

- **`is_trade_signal` est toujours False.** `explain()` rappelle explicitement « **NOT a trading
  signal** » et « ne décrit pas le marché réel ».
- Les seuils sont **non calibrés** (documentés comme illustratifs) — ce n'est pas un indicateur
  de marché déguisé.
- Entrée synthétique uniquement (Step 49) ; le calcul sur données réelles viendra plus tard.

## Résultats scénarios

13/13 scénarios classent vers le régime attendu — cf
[`../../reports/step49_synthetic_scenario_results.csv`](../../reports/step49_synthetic_scenario_results.csv).
