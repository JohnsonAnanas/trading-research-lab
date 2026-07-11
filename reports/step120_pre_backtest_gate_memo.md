# Step 120 — Pre-Backtest Gate Memo

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL.** Read-only ; aucun PnL, rendement forward, Sharpe/CAGR,
> buy/sell, allocation. Survivre à la réfutation **n'est pas** un edge.

_Bilan du pack 111-120 : PIT strict branché, carte re-vérifiée, top-5 réfutées sans regarder la
performance._

## 1. Le PIT strict change-t-il la carte ?

**Non.** Panel sous `known_at` strict (calendrier de marché, next-session) vs D+1 MVP : **0 jour de
label de régime différent**, distribution et matrice de transition **identiques**. Sur une grille de
jours de bourse, « close connu à la prochaine session » ≡ « D+1 calendaire » pour la visibilité.
**Constat honnête** : le MVP n'introduisait pas de lookahead au pas quotidien. Le strict est adopté
(défendabilité + correction autour des fériés + prérequis backtest), mais la carte est **robuste**.

## 2. Quelles hypothèses survivent à la réfutation non-PnL ?

- **H13** (proxy crédit voit les stress que l'OAS rate) — **PASS** (drawdown −22/−20/−17 % dans
  COVID/2022/banking, OAS absent) → mais **WATCH** (distinction vs VIX à prouver, 3 épisodes).
- **H09** (tech étroit + breadth faible = état distinct) — **PASS** (120 j, multi-label, breadth).
- **H07** (commodity = inflation seulement si l'énergie confirme) — **PASS** (0.49 vs 0.33).

## 3. Lesquelles meurent avant backtest ?

- **H11** (dispersion pique aux transitions) — **KILL** : la dispersion est **plus basse** aux
  transitions (0.0586) qu'à l'intérieur (0.0628). Réfutée par la structure.
- **H04** (vrais régimes plus persistants que no_clear) — **KILL** : `no_clear_signal` (run médian
  3) est **plus** persistant que `growth_risk_on` (2). Réfutée.

→ **2 des 5 « meilleures » idées tuées sans aucun PnL.** C'est exactement le but du pré-gate.

## 4. Quelle hypothèse unique mérite un futur test pré-enregistré ?

**H09** — « leadership tech étroit + breadth faible = crowding, pas broad bull ». La plus
**distincte** des proxys VIX/SPY (basée breadth), l'**occurrence** la plus large (120 j / 7.4 %),
mécanisme clair, a survécu à la réfutation. (Confirmation crowding complète voudra le skew options
plus tard — H20 — mais la version breadth est testable dès maintenant.)

## 5. Quelles métriques seraient permises dans ce futur test ?

- **Pré-test (non-PnL, autorisé maintenant)** : occurrence, persistance/run-length de l'état,
  distinctness (overlap de labels), stabilité de définition, faux positifs structurels.
- **Backtest limité (gaté, futur, sous GO + checklist verte)** : rendement forward **conditionnel
  net de coûts**, vs **benchmark**, en **out-of-sample** réservé, avec **deflated Sharpe**
  (correction multiple-testing) et **caveat de capacité**. **Jamais** de Sharpe brut in-sample.

## 6. Le lab est-il prêt pour un premier backtest limité ? **Oui/Non**

**Pas encore — mais proche.** Verts : **PIT strict ✓**, feature lineage ✓, audit no-leakage ✓, une
hypothèse pré-gate validée (H09). Rouges restants (cf `backtest_readiness_checklist_v0.md`) :
**modèle de coûts v0**, **benchmark**, **split train/test**, **plan deflated-Sharpe**, **univers
figé**, **compteur d'essais**. → Le **prochain jalon** est un **backtest LIMITÉ et pré-enregistré
d'UNE hypothèse (H09)**, sous **GO explicite**, une fois ces 5 cases cochées.

## Ce qu'on ne fait PAS

❌ stratégie/signaux/allocation · ❌ backtest/PnL/rendements forward/Sharpe (tant que la checklist
n'est pas verte ET sans GO) · ❌ traiter H09/H13/H07 comme un edge prouvé · ❌ ressusciter H11/H04 ·
❌ payer les options sans hypothèse pré-enregistrée · ❌ legacy.
