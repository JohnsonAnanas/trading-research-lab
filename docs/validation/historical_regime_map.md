# Historical Regime Map (Steps 73-78)

> ⚠️ **Carte read-only de la mécanique de marché. PAS une stratégie, PAS un signal, PAS un
> backtest, PAS de PnL.** Seuils du monitor **illustratifs, non calibrés**.

_Pipeline : known_at policy v0 → panel historique no-lookahead → timeline de régimes → validation
sur événements pré-déclarés → diagnostics de seuils → mémo de décision._

## Modules

- `data/known_at_policy.py` (Step 73) — disponibilité D+1 (prix/FRED/CBOE) / vintage (ALFRED).
- `features/historical_panel.py` (Step 74) — panel journalier 2020→2026, no-lookahead, vintage-aware.
- `validation/regime_timeline.py` (Step 75) — `build_regime_timeline`, distribution, transition matrix.
- `validation/regime_diagnostics.py` (Steps 76-77) — `event_window_check`, `regime_rule_health`.

## Ce que la carte montre (réel)

1616 jours, 0 lookahead. Régimes dominants : sideways_choppy 48.5 %, inflation_commodity 18.9 %,
broadening/recession ~8.5 %, growth 7.4 %, volatility_shock 4.5 %. **COVID 2020 = vol shock**
(capté), **AI/growth 2023-24** (visible). **Faiblesses révélées** : rates 2022 sous-détecté ;
**credit_stress/deleveraging/recovery jamais déclenchés = bug d'unité OAS (bps vs %)**.

## Statut

- **Observation read-only** : utilisable avec caveats (aveugle au crédit tant que le bug d'unité
  n'est pas corrigé).
- **Stratégie** : **non** (pas de preuve d'edge ; seuils non validés ; known_at non-PIT ; OAS court).

Rapports : `reports/step74_*` … `reports/step78_*`. Backlog : `step78_next_research_backlog.json`.
