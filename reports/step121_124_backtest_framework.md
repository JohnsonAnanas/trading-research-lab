# Steps 121-124 — Backtest Framework (costs, benchmarks, split, deflated-Sharpe plan)

> ⚠️ **Cadre figé AVANT résultat. Aucun PnL, aucun Sharpe calculé.** Code :
> `src/trading_lab/research/backtest/`.

## Step 121 — Cost model v0 (`cost_model.py`)

`CostModelV0` : `fee_bps=1.0`, `slippage_bps=3.0` (bande ETF liquide 1-5 bps), `stress_slippage_bps=25.0`
(caveat stress). `cost_bps(turnover, stressed)` linéaire en turnover (= turnover penalty). **Non
optimisé.** Tests unitaires sur le calcul.

## Step 122 — Benchmarks (`benchmarks.py`) — figés pré-résultat

| benchmark | instruments | raison |
|---|---|---|
| spy_buy_hold | SPY | beta actions passif (battre l'indice) |
| qqq_buy_hold | QQQ | beta growth/tech (H09 parle de tech → doit battre le beta tech, pas le suivre) |
| ew_sector_basket | 11 secteurs EW | contrôle « breadth » (H09 dit étroit ≠ large) |
| naive_growth_risk_on | SPY si growth_risk_on | contrôle régime-naïf (H09 ajoute-t-il vs le label seul ?) |

Interdit : choisir le benchmark après le résultat.

## Step 123 — Split temporel (`splits.py`) — figé

| split | période |
|---|---|
| train_design | 2020-01-02 → 2023-06-30 |
| validation | 2023-07-01 → 2024-12-31 |
| **oos_holdout** | **2025-01-01 → 2026-06-08** (réservé, intouché) |

Interdit : changer le split après résultats.

## Step 124 — Multiple-testing / deflated-Sharpe **plan** (`deflated_sharpe_plan.py`)

- Hypothèses considérées : 20 ; survivantes : 13 ; backtests lancés : **0**.
- **Un seul test autorisé maintenant : H09** (seule PIT_READY choisie pré-résultat, Step 119) —
  tester toutes les survivantes serait du multiple-testing abusif.
- Verdict futur = **deflated Sharpe** (López de Prado, corrigé du nombre d'essais) sur l'OOS **+**
  battre les benchmarks **net de coûts**. Jamais le Sharpe brut in-sample.
- **Aucun Sharpe calculé dans ce pack.**
