# Legacy Lessons — Whale Trader

_DRAFT_V1 — 2026-06-08. Synthèse chiffrée de ce qu'on **garde** et de ce qu'on **ne refait
plus**, tirée des rapports/verdicts du projet legacy (lecture seule dans
`../../legacy/whale_trader/`). Ce document est la mémoire dure du lab : il existe pour
éviter de re-payer les mêmes erreurs._

## Trajectoire réelle du legacy (en une phrase)

Parti pour **copier prudemment des signaux de « whales »** (SEC Form 4 / 13F), le projet
a **tué le single-name whale** (Phases 13-14), trouvé un signal momentum **ambigu**
(Phase 15), puis **pivoté vers l'allocation tactique ETF vol-target** (Phases 16-17) —
finissant par traquer en shadow du **QQQ/GLD/SPY** qui est, pour l'essentiel, **du bêta
de-risqué**.

---

## ✅ À GARDER comme leçons (les bonnes pratiques)

### 1. Garde-fous stricts (excellents)
- Paper-only **forcé** (crash si URL ≠ paper), `DRY_RUN` par défaut, kill switch, secrets
  masqués, `LIVE_TRADING` non implémenté.
- DB **isolée par phase** (phase13, phase15, phase16_etf…) → runtime jamais contaminé.
- « **Paper-track jamais lancé par daily-ops** » → séparation research/execution réelle.
- **À garder tel quel** dans le futur execution layer.

### 2. No-lookahead pris au sérieux
- Backtest event-driven sur **filing_time**, pas event date. Conscience explicite du
  survivorship (univers Alpaca = survivants). **La bonne mentalité — à systématiser.**

### 3. Walk-forward comme filtre dur
- Phase 17 : **7/10 candidats KEEP vs KILL** sur le walk-forward 3-fold. Le filtre
  fonctionnait et triait honnêtement. **À conserver comme gate central.**

### 4. Verdicts chiffrés et honnêtes
- Les docs `step-NN-verdict` listaient explicitement les faiblesses (DD 30 % > SPY,
  fenêtre bull-dominée, GLD exceptionnel non pérenne, dividendes non intégrés, slippage
  5 vs 10 bps). **Cette honnêteté est exactement la culture visée.**

### 5. Monitoring/shadow mature
- Shadow allocations, drift monitor, candidate watch, data freshness, daily-ops. Brique
  opérationnelle solide. **Réutilisable.**

### 6. Discipline de coût-effort apprise
- Phase 13 : **~33 h wall pour 0 signal**. Phase 15 : **~35 min** pour trancher. La leçon
  « concevoir le test pour échouer vite et pas cher » a été payée cher — on la garde.

### 7. Ancrage académique
- Les candidats ETF étaient rattachés à la littérature (Faber 2007 tactical allocation,
  Moskowitz et al. 2012 time-series momentum). **Un edge doit avoir un mécanisme nommé.**

---

## ❌ À NE PAS reprendre aveuglément (les pièges)

### 1. Obsession single-name / whales sans données solides
- Form 4-only **tué** : Phase 13 `th55_h30` train **−19,98 %** / test **+0,93 %** ;
  Phase 14 +short `C4` train −1,68 % / test +7,52 %. **Pas d'edge structurel.**
- 13F est **T+45 jours** (périmé) et longs only. Les whales sont **une donnée de contexte,
  pas une source de vérité**. → rétrogradé P3-P4 dans le backlog.

### 2. Backtests trop courts / fenêtre mono-régime
- Window 2020-2026 = **bull-dominée**, 1 seul vrai bear (2022), COVID V-shape mal capté.
  Aucun test sur 2008 / 2000-2002. Un Sharpe global y **cache la dépendance au régime**.
  → exiger des splits par régime et de l'OOS profond.

### 3. Le pattern test ≫ train ignoré trop longtemps
- Récurrent sur 3 phases : gap 21 pts (P13) → 9 pts (P14) → **86 pts (P15, mom_60_top)**.
  Un gap massif est un **drapeau rouge** (régime / survivorship / overfit), pas une
  bonne nouvelle. → traiter tout gros gap in/out comme suspect par défaut.

### 4. Optimisation de paramètres / variantes faibles
- Batches de **80-95 variants** par phase → risque de data-snooping. Garder les
  `KEEP_VALIDATED` sans correction multiple testing explicite était limite.
  → budgéter les tests + correction (Deflated Sharpe) + OOS vierge.

### 5. Confusion stratégie vs recherche → redécouvrir du bêta
- La « meilleure » survivante `B_qqq_or_gld` : Sharpe 1,08, CAGR +17,7 %, mais **DD 29,96 %
  > SPY 25,38 %**. C'est **QQQ + hedge or**, dépendant d'un GLD exceptionnel (2022-2024).
  Le shadow daily ne traque plus que QQQ/SPY/GLD vol-target. → **« battre SPY en absolu en
  bull » n'est pas un edge.** Exiger surperformance risk-adjusted nette ET mécanisme non
  réductible au bêta.

### 6. Obsession paper-track / prolifération
- 116 reports, 55 docs, **2 copies** du projet (`outputs/` + `C:\WhaleTrader`),
  `_pytest_tmp*` partout, fichiers `.tmp`, scripts `.bat`/`.ps1` dispersés. Le projet est
  devenu **un tas de scripts**. → registre d'expériences + frontières de modules + un seul
  point d'entrée (cf [`../04_infrastructure_design/lab_architecture_questions.md`](../04_infrastructure_design/lab_architecture_questions.md)).

### 7. Dérive silencieuse de la thèse
- Le projet a glissé de « whales » à « ETF vol-target » **sans décision explicite de
  pivot**. → relire la [`../00_foundation/trading_lab_vision.md`](../00_foundation/trading_lab_vision.md)
  avant chaque step pour détecter la dérive.

---

## Détails techniques à retenir (opérationnels)

- **Cache-bars OBLIGATOIRE avant le shadow vol-target**, sinon l'allocation se fige (la
  donnée n'est pas fraîche → exposure figée). Leçon opérationnelle dure.
- **Dividendes non intégrés** dans les backtests ETF → biais baissier uniforme (à corriger,
  même si cohérent entre candidats).
- **Slippage** : 5 bps optimiste sur ETF liquides ; 10 bps ampute le Sharpe de 0,05-0,10.
  Toujours tester la sensibilité.

---

## Ce que ça implique pour le lab

1. **Commencer par macro/régime/cross-asset/vol sur instruments liquides** — pas le
   single-name.
2. **Traiter tout résultat spectaculaire comme suspect** (gap test/train, Sharpe élevé).
3. **Garder les garde-fous, le walk-forward, le monitoring, l'honnêteté des verdicts.**
4. **Refonder l'infra** pour éviter le tas de scripts (registre, point-in-time, 1 copie).
5. **Step 45C = Legacy Code Salvage Audit** : décider froidement quelles briques
   (backtest engine, execution guards, adapters, monitoring) sont récupérées — cf
   [`../04_infrastructure_design/future_system_blueprint.md`](../04_infrastructure_design/future_system_blueprint.md).
