# Step 132 — H09 Frozen Watch Protocol

> ⚠️ **Le test H09 est FIGÉ.** On le suit jusqu'à maturité OOS. **Aucun retuning, aucun nouveau
> test, aucun rendement** tant que les épisodes ne sont pas matures.

## Invariants (identiques à Step 131, commit `f1616eb`)

| élément | valeur figée | hash (step131 manifest) |
|---|---|---|
| spec H09 | tech>0.05 & breadth<0.50 & disp≤0.12 & régime∉{vol_shock,recession,credit,delev,liquidity} | `ac03fa199f4e3f4b` |
| split | train/val/**oos_holdout 2025-01-01→2026-06-08** | `66f7e9d68d804ee9` |
| benchmarks | spy/qqq buy-hold, ew_sector_basket, naive_growth_risk_on | `3eb0198692110b98` |
| cost model | 1+3 bps (25 stress), linéaire turnover | `fdd70262bb4ee5bb` |
| horizon | **21 sessions** | — |

run_id de référence : `b115b88834a4` (résultat = NEEDS_MORE_OOS).

## Règle de suivi

1. **Aucune modification** de spec/split/benchmarks/cost/horizon. Le runner **refuse** si un hash
   change (`docs/research/h09_frozen_rerun_protocol.md`).
2. **Aucun calcul de rendement** sur un épisode tant qu'il n'est pas `measurable` (forward 21j
   complet dans les données). Cf `step133_h09_event_maturity.csv`.
3. **Re-exécuter le MÊME test** (`python tools/run_h09_backtest.py --go`) seulement quand de
   nouveaux épisodes sont matures — pas avant.
4. **H09 reste `ACTIVE_OOS_WATCH`** dans le registre ; H07/H13 en attente ; H11/H04 KILL (Step 138).

## Prochaines dates éligibles (par épisode actif OOS)

| épisode | décision | forward 21j complet | statut |
|---|---|---|---|
| 1 | 2026-05-13 | **2026-06-15** | pending (mesurable ~7 j après la fin des données) |
| 2 | 2026-05-18 → 05-22 | 2026-06-25 | pending |
| 3 | 2026-05-27 → 06-04 | 2026-07-08 | pending |

→ Le **premier** épisode devient mesurable vers **2026-06-15**, l'ensemble d'ici **2026-07-08**.
On ne touche à rien jusque-là.
