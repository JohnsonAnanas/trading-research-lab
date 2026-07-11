# Step 74 — Historical Feature Panel v0

_Panel journalier no-lookahead **2020-01-02 → 2026-06-08** (1616 jours de bourse), reconstruit
sous la politique known_at v0 (Step 73). **Read-only ; aucun signal, stratégie, backtest, PnL,
fetch.**_

## Construction

- **Prix/FRED/CBOE** (finaux) : gate de disponibilité **D+1** (no-lookahead **et** vintage-exact).
- **ALFRED** : vraie vintage `value as known at t` (step function sur `realtime_start`).
- À chaque date `t`, chaque feature n'utilise que les observations **visibles à t**.
  `lookahead_fail = 0` **par construction**.

## Couverture

- **1616 dates**, **24 features** (les 23 du monitor + niveaux). Détail :
  `step74_historical_feature_coverage.csv`.
- Features prix (returns 63j, SMA200) **absentes au début** (besoin de 64/201 barres) → premières
  classifications possibles ~mi-2020 ; `unknown` 1.3 % des jours (début d'historique).
- **OAS crédit** (HY/IG) présents seulement à partir de **2023-06** (limited_history, cf Step 67).
- net liquidity / NFCI / breakeven : PIT (ALFRED vintages) sur toute la fenêtre.

## Acceptance

- ✅ couverture rapportée par feature ; ✅ missingness explicite (early history, OAS ~3 ans) ;
- ✅ lignée `source_snapshot` via le lake ; ✅ **0 lookahead FAIL** (gate known_at).

## Artefact / garde-fous

JSONL gitignoré : `data/lake/features/historical_panel/step74_historical_panel.jsonl` (1 ligne/jour,
features only). Coverage CSV committé. Aucun PnL/rendement forward. `is_trade_signal=False`.

Alimente la timeline de régimes read-only (Step 75).
