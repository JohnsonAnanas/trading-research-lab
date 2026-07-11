# Step 110 — Milestone Memo: Edge Hypothesis Lab v0 + PIT Roadmap

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL / NOT ADVICE.** Read-only ; aucun rendement forward, PnL,
> backtest, buy/sell, allocation. Une hypothèse RESEARCH_READY n'est **pas** un edge prouvé.

_Bilan du pack 101-110 : ontologie + 20 hypothèses falsifiables + registre + protocole de
réfutation + screening structurel + priorisation + roadmap PIT (design + calendrier) + checklist
backtest._

## 1. Hypothèses les plus prometteuses

Top 5 (RESEARCH_READY, structurellement saines, falsifiables, distinctes du bêta) :
- **H13** — le proxy `hyg_drawdown` voit les stress crédit que l'OAS PIT rate (comble la pire lacune).
- **H11** — la dispersion sectorielle pique aux transitions de régime (marqueur testable).
- **H04** — un vrai régime est plus persistant que `no_clear_signal` (asymétrie de run-length).
- **H09** — leadership tech étroit + breadth faible = crowding, pas broad bull.
- **H07** — la commodity n'est inflation que si l'énergie confirme (filtre de confirmation).

**Réserve dure** : « prometteur » = **pas encore mort**, pas « a un edge ». Aucune n'a vu un seul
rendement.

## 2. Hypothèses mortes immédiatement

**H14** seulement (KILL conceptuel) : « crédit risk-off + spike vol » est une **quasi-tautologie**
(deux proxys du même risk-off) → non falsifiable de façon informative.

## 3. Données qui bloquent les meilleures idées

- **Skew/surface options** : bloque **H20** (crowding confirmé par le skew) et limite H09/H19.
- **Historique OAS PIT court (2023+)** : met **H03 et H12** en WATCH (impossible de valider un
  lead-lag crédit sur ~3 ans).
- **Un seul cycle (2020-2026)** : fragilise la généralité des hypothèses de séquence (**H17/H18**
  reflation) — besoin de plus d'historique multi-cycle.
- **Rareté** : **H19** (euphorie 0.1 % des jours) → trop rare pour valider maintenant.

## 4. Le lab est-il backtest-ready ?

**Non.** Checklist `backtest_readiness_checklist_v0.md` majoritairement rouge : PIT **D+1 MVP** (pas
strict), **pas de modèle de coûts**, **pas de benchmark**, **pas de split train/test**, **pas de
plan deflated-Sharpe**. Lineage + audit no-leakage ✅, mais insuffisant seul.

## 5. Chemin minimal vers le 1er backtest propre

1. **Brancher le PIT strict** dans le panel : `market_calendar.close_known_at_session` (FAIT en
   skeleton, Step 107) pour prix/CBOE + **lag de release ouvré** pour FRED (cf
   `pit_hardening_design.md`). Re-générer la carte et vérifier la stabilité (sanity, pas optim).
2. **Modèle de coûts v0** (frais + slippage) + **benchmark** (buy-&-hold / régime-naïf) +
   **split train/test** (walk-forward) + **plan deflated-Sharpe** + **compteur d'essais**.
3. **Choisir UNE** hypothèse du top-5, la formaliser en **mesure falsifiable sans returns d'abord**
   (ex. H13 : le drawdown HYG précède-t-il le stress ?), puis **un seul** test OOS pré-enregistré.
4. Audit no-leakage indépendant avant de regarder la moindre perf.

## 6. Les options payantes sont-elles justifiées par une hypothèse précise ?

**Pas encore.** Une hypothèse précise existe (**H20** : crowding confirmé par le skew ; + régimes
faibles vol_shock/deleveraging/bubble qui veulent des précurseurs options), **mais** H20 est
NEEDS_DATA et H19 trop rare — **aucune n'est dans le top-5 validable**. Acheter le skew maintenant
serait prématuré. **Justifié seulement quand** : (a) le PIT strict est en place, (b) la version
**price-only** d'une hypothèse de crowding a été montrée insuffisante, (c) une hypothèse options
précise est pré-enregistrée. → Revisiter après le durcissement PIT et le test des top-5 gratuites.

## Verdict jalon (Step 110)

Le lab est passé d'« observation » à « **hypothèses falsifiables gérées** » : 20 hypothèses
ontologisées, enregistrées, réfutées, screenées, priorisées (1 KILL, 2 NEEDS_DATA, 4 WATCH, 13
RESEARCH_READY, top-5 gaté), **sans jamais regarder la performance**. **Prochain : durcir le PIT +
remplir la checklist backtest, puis tester UNE hypothèse proprement.** Aucune n'a le droit de
devenir stratégie avant ça.

## Ce qu'on ne fait PAS

❌ stratégie/signaux/allocation · ❌ backtest/PnL/rendements forward/Sharpe · ❌ payer une donnée sans
hypothèse pré-enregistrée + GO · ❌ traiter RESEARCH_READY comme un edge · ❌ legacy.
