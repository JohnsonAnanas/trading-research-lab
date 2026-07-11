# Trading Lab Vision

_DRAFT_V1 — 2026-06-08. Document de cadrage. À relire avant chaque step pour vérifier
qu'on ne dérive pas (le legacy a dérivé ; cf
[`../05_experiment_backlog/legacy_lessons_from_whale_trader.md`](../05_experiment_backlog/legacy_lessons_from_whale_trader.md))._

## Ambition

Construire un **laboratoire sérieux de recherche financière et trading quantitatif** :
une machine à comprendre les marchés et à tester des hypothèses d'edge avec rigueur.
L'objectif n'est pas de produire vite une stratégie rentable, mais de produire de la
**connaissance fiable** — des thèses robustes, des protocoles reproductibles, une base
de données propre, et une capacité à invalider rapidement les mauvaises idées. La
rentabilité, si elle vient, sera la conséquence d'un processus correct, pas son point
de départ.

## What This Is Not

- **Pas un bot de trading rapide.** On ne court pas après le prochain trade.
- **Pas une collection de backtests opportunistes.** Un backtest sans thèse préalable
  est du data-mining déguisé.
- **Pas un projet QQQ/GLD.** Le legacy a fini par redécouvrir du bêta QQQ avec un hedge
  or et l'a appelé « stratégie ». On ne refait pas ça.
- **Pas un projet « whales only ».** Les signaux insiders/13F sont une donnée parmi
  d'autres, pas une source de vérité (le single-name whale a été tué en Phase 13/14).
- **Pas une machine à signaux naïfs.** Un signal sans mécanisme économique et sans test
  out-of-sample n'est pas un signal, c'est une corrélation.

## What This Is

- **Knowledge-driven research lab.** La connaissance (mécaniques de marché, structure
  des données) précède et guide la recherche d'edge.
- **Data-driven opportunity discovery.** On cartographie les données disponibles et on
  cherche les zones où elles pourraient révéler une inefficience.
- **Hypothesis testing system.** Chaque idée devient une hypothèse falsifiable testée
  selon un protocole fixe.
- **Market understanding engine.** Comprendre *pourquoi* un edge existe vaut plus que
  trouver *qu'il* existe sur un backtest.
- **Future execution layer only after validation.** L'exécution (même paper) ne vient
  qu'après discovery → validation → shadow observation.

## Core Questions

Les questions fondamentales que le lab doit savoir poser pour chaque piste :

1. **Où** peut exister un edge ? (quelle classe d'actifs, quel horizon, quel régime ?)
2. **Pourquoi** cet edge existerait-il ? (prime de risque, contrainte structurelle,
   biais comportemental, friction de flux ? — un edge sans cause est suspect)
3. **Quelles données** le révèlent ? (et ces données sont-elles point-in-time,
   accessibles, peu biaisées ?)
4. **Comment savoir si c'est une illusion ?** (survivorship, lookahead, data-snooping,
   régime unique, overfitting — quel test casserait l'idée ?)
5. **Comment le tester** proprement ? (benchmark, coûts, in/out-of-sample, walk-forward)
6. **Comment le surveiller live ?** (shadow observation avant tout capital)

## Success Definition

Le succès du lab ne se mesure **pas** au nombre de stratégies trouvées, mais à la
qualité du processus :

- **Produire des thèses robustes** — étayées par un mécanisme, pas seulement par une courbe.
- **Invalider vite les mauvaises idées** — le KILL rapide est une victoire (cf Phase 15 :
  ~35 min pour trancher vs ~33 h gaspillées en Phase 13).
- **Construire une base de données utile** — propre, versionnée, point-in-time, réutilisable.
- **Construire des protocoles rigoureux** — un cycle de recherche reproductible et auditable.
- **Trouver des edges testables** — peu, mais réels et compris.
- **Ne pas confondre backtest et vérité** — un backtest est une mesure bruitée sous
  hypothèses ; ce n'est pas une preuve.

## Principe directeur

> On préfère **comprendre pourquoi quelque chose marche** plutôt que de chercher un
> paramètre qui marche. On accepte d'avance que **~90 % des idées doivent mourir**, et
> on construit la machine pour les tuer vite et proprement.
