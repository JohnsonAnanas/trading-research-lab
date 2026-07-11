# Step 140 — Decision Memo: H09 Watch + Historical Power Plan

> ⚠️ **NO PnL, NO forward returns, NO Sharpe, NO retuning, NO new hypothesis test, NO buy/sell/
> allocation, NO broker, NO paid data, NO fetch.** Read-only discipline.

_« Step 131 n'a pas échoué, il a refusé de mentir. »_ Ce pack **préserve** l'intégrité de H09
jusqu'à maturité au lieu de chercher une autre idée pour combler le silence statistique.

## Ce qui a été fait

- **H09 figé** (`ACTIVE_OOS_WATCH`) : mêmes hashes spec/split/benchmarks/cost que Step 131, horizon
  21 inchangé, runner qui **refuse** tout changement (`h09_frozen_rerun_protocol.md`).
- **Tracker de maturité** (`step133_h09_event_maturity.csv`) : 3 épisodes OOS (1+5+7 jours), **tous
  pending** ; 1er mesurable **~2026-06-15**, ensemble d'ici **2026-07-08**. Aucun rendement calculé.
- **Audit de puissance** : 13 jours chevauchants ≈ **3 observations indépendantes** (épisodes), pas
  13 ; il faut **plusieurs dizaines d'épisodes multi-cycles** pour un verdict robuste — pas un seuil
  magique.
- **Plan d'extension historique** : utile **pour H09** seulement jusqu'à **2018-06** (XLC inception
  plafonne la breadth 11-secteurs), via Tiingo (même archi, gratuit, **sous GO fetch séparé**) ;
  pré-2018 exigerait de redéfinir la breadth = **nouvelle hypothèse**, pas H09.
- **Discipline de file** : H09=ACTIVE_OOS_WATCH, H07/H13=RESEARCH_READY_WAITING, H11/H04=KILL
  (registre, idempotent). Interdiction de tester H07/H13 tant que H09 n'a pas de verdict, sauf GO
  explicite avec compteur d'essais.
- **Daily intel** : section read-only « active pre-registered watches » (H09, épisodes pending,
  jours jusqu'à maturité, **aucun résultat**). `is_trade_signal=false`.

## Prochaine décision rationnelle

1. **Ne rien faire** jusqu'à la maturité du 1er épisode (~2026-06-15).
2. **Re-exécuter le MÊME test** (`python tools/run_h09_backtest.py --go`, hashes inchangés) quand
   des épisodes deviennent `measurable` — au mieux statut **WATCH**, jamais « edge prouvé » sur si
   peu d'épisodes.
3. **Optionnel, sous GO fetch** : étendre les ETF à **2018-06** (Tiingo) pour +1 épisode de cycle
   (Q4-2018) — sans retuning.
4. **Ne pas** tester H07/H13, ne pas payer les options, ne pas redéfinir la breadth.

## Statut du lab

Test H09 **figé et suivi proprement** ; pipeline de discipline d'hypothèses en place (KILL/WATCH/
WAITING) ; daily intel reflète les watches sans rien promettre. **Aucun edge prouvé, aucun mensonge
statistique.** Le lab attend que la réalité fournisse les données, pas l'inverse.

## Ce qu'on ne fait PAS

❌ PnL/Sharpe/forward returns · ❌ retuning de spec/split/horizon · ❌ nouveau test d'hypothèse sans
GO+compteur · ❌ buy/sell/allocation/broker · ❌ données payantes · ❌ fetch sans GO · ❌ legacy.
