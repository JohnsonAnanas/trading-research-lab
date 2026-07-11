# Step 131 — First Limited Backtest: H09, OOS Holdout Only (pre-registered)

> ⚠️ **Un seul test. H09 uniquement. OOS uniquement. Cadre figé (`f1616eb`). Aucun retuning, aucun
> capital, aucun ordre.** `is_trade_signal=false`. Statut **plafonné** : avec si peu d'observations,
> l'edge ne peut **pas** être prouvé.

**run_id** : `b115b88834a4` · intégrité : **PASS** (spec/split/benchmarks/cost inchangés ; hashes
dans `step131_integrity_manifest.json`) · anti-fuite : **PASS** (PIT strict, `lookahead_fail=0`,
entrée 2026-05-14 strictement après la décision 2026-05-13, horizon 21 j).

## Ce qui a été mesuré

- OOS holdout : **2025-01-01 → 2026-06-08**, 358 jours.
- Jours **H09-actifs en OOS : 13** — mais **tous concentrés dans les 4 dernières semaines**
  (2026-05-13 → 2026-06-04, 3 épisodes).
- Horizon figé : 21 sessions. Or les 13 jours actifs sont **à moins de 21 sessions de la fin des
  données** ⇒ **0 jour dispose d'une fenêtre forward 21j complète** ⇒ **`n_active_used = 0`**.

→ **Le test forward est INCONCLUSIF par récence** : le futur à 21 j de ces jours **n'existe pas
encore** dans les données. Aucun excess net de coûts n'est calculable (SPY/QQQ/EW = `None`).

## Résultat : **NEEDS_MORE_OOS**

| champ | valeur |
|---|---|
| statut | **NEEDS_MORE_OOS** |
| statistical_power | **LOW** |
| result_can_prove_edge | **false** |
| excess vs SPY/QQQ/EW (net) | **indéterminé** (0 observation) |
| significance | NOT_ESTABLISHED (n=0 mesurable, fenêtres 21j chevauchantes, 20 essais) |
| promote_possible / strategy_ready | **false / false** |

## Réponses

1. **H09 bat-elle les benchmarks OOS net de coûts ?** **Indéterminé.** Aucun forward 21j mesurable
   (les jours actifs n'ont pas encore 21 sessions de futur). Aucun excess calculable.
2. **Crédible vu n=13 ?** **Non** — et en réalité **n mesurable = 0**. Aucune significativité ;
   deflated Sharpe non calculable. Power LOW (en fait nul).
3. **KILL / WATCH / NEEDS_MORE_OOS ?** **NEEDS_MORE_OOS.** H09 n'est **ni tuée ni validée** : on n'a
   littéralement pas pu observer le forward. (Pas de KILL : rien ne contredit la thèse ; pas de
   WATCH-edge : rien ne la soutient non plus.)
4. **Justifie options/skew ?** **Non, pas maintenant.** On n'a même pas pu tester la version
   price-only ; ne pas dépenser tant que le test n'est pas au moins **concluant et ambigu (WATCH)**.
5. **Est-ce une stratégie ?** **NON.**
6. **Prochaine décision rationnelle ?** **Ré-exécuter le MÊME test pré-enregistré (mêmes hashes) plus
   tard**, quand ≥ 21 sessions se seront écoulées après les jours actifs (≈ à partir de juillet 2026)
   et/ou quand de nouveaux épisodes OOS apparaîtront. **Ne rien promouvoir, ne pas retuner.** Option
   complémentaire : **étendre l'historique** (plus de cycles) pour obtenir des épisodes OOS
   mesurables. H09 reste **en observation**.

## Garde-fous respectés

✅ un seul test · ✅ H09 only · ✅ OOS only · ✅ aucun retuning · ✅ aucune nouvelle hypothèse ·
✅ aucun capital/broker/ordre · ✅ pas de Sharpe brut promu en verdict · ✅ data/lake + registry
gitignorés. Artefacts : `step131_h09_oos_backtest.json`, `step131_h09_oos_trades_or_events.csv`,
`step131_integrity_manifest.json`.

## Note honnête

Le cadre a fait **exactement** son travail : exécuter **un** test propre, refuser toute
interprétation au-delà des données. Le résultat n'est pas « H09 marche » ni « H09 est nulle » —
c'est « **les données OOS ne permettent pas encore de trancher** ». C'est la bonne réponse d'un lab
discipliné, pas une déception : on a évité de se raconter une histoire sur 13 jours sans futur.
