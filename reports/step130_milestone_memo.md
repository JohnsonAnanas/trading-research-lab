# Step 130 — Milestone Memo: H09 Backtest Framework Ready

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL.** Aucun PnL, Sharpe, rendement forward, buy/sell, allocation,
> broker. Le backtest réel est Step 131, sous GO explicite.

## 1. H09 est-elle pré-enregistrée proprement ?

**Oui.** `docs/research/h09_pre_registered_spec.md` fige : l'état (tech_vs_market>0.05 ET
breadth<0.50 ET dispersion≤0.12), les **exclusions** de régimes (vol_shock/recession/credit/
deleveraging/liquidity), l'**horizon** (21 j), et **ce qui la tue**. Seuils figés **avant** tout
résultat ; H09 a survécu à la réfutation non-PnL (Step 117).

## 2. Le harness est-il prêt ?

**Oui, en dry-run.** `BacktestHarness.dry_run()` charge panel/coûts/benchmarks/split, compte les
dates et les jours H09-actifs par split, vérifie features + no-lookahead — et **ne calcule aucun
rendement** (pas de méthode de PnL ; testé). Preflight = **PASS** (9/9 checks).

## 3. Les benchmarks sont-ils justes ?

**Oui** — 4 benchmarks figés pré-résultat, dont les **bons contrôles** pour H09 : `qqq_buy_hold`
(beta tech : H09 doit battre le tech, pas le suivre), `ew_sector_basket` (contrôle breadth),
`naive_growth_risk_on` (H09 ajoute-t-il vs le label régime seul ?), `spy_buy_hold` (beta).

## 4. Les coûts sont-ils défendables ?

**Oui, conservateurs** : 1 bps fee + 3 bps slippage (bande ETF liquide 1-5 bps), 25 bps en stress,
linéaires en turnover, non optimisés. Simples (v0) mais honnêtes.

## 5. Le split protège-t-il l'OOS ?

**Oui** : `oos_holdout = 2025-01-01 → 2026-06-08` **réservé**, jamais utilisé pour le design ;
train 2020→2023-06, validation 2023-07→2024. Figé (interdit de le changer après résultats).
**Caveat** : seulement **13 jours H09-actifs** en OOS → faible puissance, verdict prudent.

## 6. Peut-on lancer Step 131 = premier backtest limité H09 ?

**Cadre prêt (vert), mais NO-GO sans accord explicite.** Le preflight passe ; il manque seulement
le **GO de Damien** (et l'implémentation de `tools/run_h09_backtest.py`, volontairement absente).
Quand GO : **un seul** test, H09 uniquement, **OOS holdout**, net de coûts, vs benchmarks,
**deflated Sharpe** — jamais de Sharpe brut in-sample.

## Verdict jalon (Step 130)

Le lab a un **cadre de backtest pré-enregistré complet et vert** sans avoir regardé la moindre
performance : coûts, benchmarks, split, plan deflated-Sharpe, spec H09 figée, abstraction
d'exposition (non-trade), harness dry-run, preflight PASS. **Prochain = Step 131** (premier
backtest limité H09) **uniquement sous GO explicite**. Caveats à garder en tête : OOS petit, thèse
crowding partielle (skew options manquant), un seul cycle.

## Ce qu'on ne fait PAS

❌ lancer le backtest sans GO · ❌ PnL/Sharpe/rendements forward · ❌ buy/sell/allocation/broker ·
❌ changer benchmarks/split/spec après résultat · ❌ tester d'autres hypothèses (multiple-testing) ·
❌ payer les options · ❌ legacy.
