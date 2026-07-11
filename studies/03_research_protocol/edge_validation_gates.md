# Edge Validation Gates

_DRAFT_V1 — 2026-06-08. Les niveaux par lesquels une idée doit passer pour mériter du
capital. Chaque niveau a des **critères d'entrée**, des **critères de sortie** (pour
monter), des **raisons de rejet**, et les **preuves** exigées. Une idée descend ou est
RETIRED dès qu'elle échoue — elle ne « saute » jamais un niveau. Reprend et formalise les
« lanes » A/B/C du legacy._

## Vue d'ensemble

```
IDEA → THESIS → DATA_READY → BACKTEST_CANDIDATE → ROBUSTNESS_CANDIDATE
     → SHADOW_CANDIDATE → PAPER_CANDIDATE → CAPITAL_CANDIDATE
                                                   ↘ RETIRED (à tout moment)
```

Mapping legacy : **Lane A** ≈ IDEA/THESIS (exploratoire), **Lane B** ≈
BACKTEST/ROBUSTNESS_CANDIDATE (`KEEP_VALIDATED`), **Lane C** ≈ SHADOW/PAPER_CANDIDATE.
Le legacy n'a jamais dépassé Lane C — aucun capital, par design.

---

## 1. IDEA
- **Entrée** : une observation de marché formulée en une phrase.
- **Sortie (→ THESIS)** : un mécanisme économique crédible est proposé.
- **Rejet** : pas de mécanisme imaginable → c'est du bruit, on archive.
- **Preuve** : la note d'observation.

## 2. THESIS
- **Entrée** : observation + mécanisme (prime de risque / contrainte / biais / flux).
- **Sortie (→ DATA_READY)** : hypothèse falsifiable écrite (template) avec règle
  d'invalidation et benchmark **définis**.
- **Rejet** : mécanisme non falsifiable, ou réductible à un facteur déjà connu sans
  apport (« momentum déguisé »).
- **Preuve** : fiche d'hypothèse complète (cf [`hypothesis_protocol.md`](hypothesis_protocol.md)).

## 3. DATA_READY
- **Entrée** : thèse + liste de données nécessaires.
- **Sortie (→ BACKTEST_CANDIDATE)** : données disponibles, **point-in-time**,
  survivorship-free, coûts modélisables ; univers défini.
- **Rejet** : données non point-in-time, trop biaisées, inaccessibles, ou trop chères vs
  edge attendu.
- **Preuve** : note de disponibilité données + plan d'ingestion (sans encore coder la
  stratégie).

## 4. BACKTEST_CANDIDATE
- **Entrée** : données prêtes + design de test figé (univers, horizon, fenêtres in/out).
- **Sortie (→ ROBUSTNESS_CANDIDATE)** : signal **positif net de coûts** vs benchmark en
  in-sample **ET** out-of-sample, sans red flag majeur.
- **Rejet** : pas d'edge net ; gap in/out massif inexpliqué (cf legacy mom_60_top : gap
  86 pts) ; performance portée par 1-3 outliers.
- **Preuve** : rapport backtest conforme à la checklist
  [`backtest_standards.md`](backtest_standards.md), tagué `EXPLORATORY`.

## 5. ROBUSTNESS_CANDIDATE
- **Entrée** : candidat ayant passé in/out-of-sample.
- **Sortie (→ SHADOW_CANDIDATE)** : **walk-forward ≥2/3 folds positifs**, stabilité des
  paramètres (plateau), sensibilité aux coûts acceptable, comportement compris par régime,
  correction multiple-testing passée.
- **Rejet** : `KILL_WF` (walk-forward échoué), optimum fragile, dépendance à un seul
  régime sans justification, Sharpe s'effondre à coûts réalistes.
- **Preuve** : rapport walk-forward + analyse de régime + test de stabilité.
  (Équivalent du legacy `KEEP_VALIDATED`.)

## 6. SHADOW_CANDIDATE
- **Entrée** : candidat robuste validé walk-forward.
- **Sortie (→ PAPER_CANDIDATE)** : **30-60 jours de shadow logging** live (décisions
  enregistrées sans capital) cohérents avec le backtest ; pas de divergence d'allocation
  anormale ; data pipeline live stable.
- **Rejet** : divergence forte backtest/live, instabilité des allocations, problème de
  fraîcheur de données (cf leçon legacy : cache-bars obligatoire avant le shadow, sinon
  allocation figée).
- **Preuve** : logs shadow horodatés + comparaison backtest vs live.

## 7. PAPER_CANDIDATE
- **Entrée** : shadow concluant.
- **Sortie (→ CAPITAL_CANDIDATE)** : paper trading réel (broker paper, ex. Alpaca paper)
  sur une période significative, exécution/slippage/latence réels conformes aux hypothèses,
  garde-fous risque opérationnels.
- **Rejet** : slippage/latence réels pires que modélisés, fills irréalistes, comportement
  opérationnel instable.
- **Preuve** : journal paper trading + écart exécution vs modèle.

## 8. CAPITAL_CANDIDATE
- **Entrée** : paper trading concluant + mécanisme toujours compris.
- **Sortie** : décision **humaine** d'allouer du capital réel, taille initiale petite,
  plan de scaling et de kill explicite. (Le lab ne franchit ce gate **qu'avec validation
  explicite de Damien** — jamais automatiquement.)
- **Rejet** : doute sur le mécanisme, capacité insuffisante, régime devenu défavorable,
  meilleur usage du capital ailleurs.
- **Preuve** : dossier de promotion complet (toute la chaîne de gates documentée).

## RETIRED
- **Entrée** : depuis n'importe quel niveau, dès qu'une idée échoue un critère ou que son
  edge disparaît live.
- **Action** : documenter **pourquoi** (régime, overfit, coûts, données, capacité). Un
  KILL bien documenté évite de re-tester la même impasse et nourrit
  [`../05_experiment_backlog/legacy_lessons_from_whale_trader.md`](../05_experiment_backlog/legacy_lessons_from_whale_trader.md).
- **Preuve** : note de retrait avec la cause.

---

## Règles transverses

- **On ne saute pas de niveau.** Pas de capital sans paper, pas de paper sans shadow, pas
  de shadow sans walk-forward.
- **Tagging obligatoire** : tout artefact porte son niveau (`EXPLORATORY`,
  `ROBUSTNESS_CANDIDATE`, …). Le legacy le faisait — on garde.
- **Isolation** : chaque candidat a ses données/DB isolées (le legacy isolait une DB par
  phase) pour ne jamais contaminer le runtime ni les autres expériences.
- **Le RETIRE est la sortie la plus fréquente et la plus saine.** ~90 % des idées doivent
  finir RETIRED. C'est le signe que les gates font leur travail.
