# Trading Lab Mission

_DRAFT_V1 — 2026-06-08. L'ambition réelle du lab, version consolidée et ancrée._

## Mission

Construire un **moteur de recherche d'edges** financiers : un système qui découvre,
comprend, teste et invalide des hypothèses d'inefficience de marché avec rigueur, sur des
données point-in-time, et qui ne promeut au capital que les rares edges ayant survécu à une
validation hostile. La finalité première est la **connaissance fiable** (thèses robustes,
base de données propre, protocoles reproductibles), pas la production rapide d'une stratégie.

## Ce que le lab n'est PAS

- **Pas un bot de trading.** L'exécution est le dernier maillon, gelé en quarantaine.
- **Pas une stratégie QQQ/GLD.** Le legacy a fini par redécouvrir du bêta tech + hedge or et
  l'a appelé « stratégie » (cf [`../05_experiment_backlog/legacy_lessons_from_whale_trader.md`](../05_experiment_backlog/legacy_lessons_from_whale_trader.md)). On ne refait pas ça.
- **Pas un système paper-first.** Le paper trading est un sandbox d'observation tardif, pas
  le centre de gravité (l'obsession paper-track était une erreur legacy).
- **Pas une usine à backtests opportunistes.** Un backtest sans thèse préalable est du
  data-mining (la « factor zoo » : 382 facteurs publiés, Harvey-Liu-Zhu 2016 — la plupart
  fragiles).
- **Pas une machine à signaux naïfs.** Un signal sans mécanisme économique et sans OOS n'est
  qu'une corrélation.

## Ce que le lab EST

- **Moteur de découverte d'edges** : cartographier où une inefficience peut exister et
  pourquoi (prime de risque, contrainte structurelle, biais comportemental, friction de flux).
- **Système de validation** : hypothèse falsifiable → données PIT → in/out-of-sample →
  walk-forward → régimes → coûts/capacité → shadow → (éventuel) capital sous GO humain.
- **Couche de données** propre, point-in-time, versionnée, auditable (lineage).
- **Moteur de compréhension marché** : un cadre de régimes pour savoir *quel edge marche
  quand* — car le régime macro module tout (leçon centrale 45C).

## Pourquoi cette mission est réaliste pour un lab solo

- Les **primes de risque structurelles** (equity, term, credit, carry, VRP) et les
  **anomalies documentées** (momentum, value, quality, low-vol) sont publiques, robustes sur
  des décennies et **capacitaires** — accessibles sans infrastructure HFT.
- Les **données prioritaires sont gratuites** (FRED/ALFRED, OHLCV) ou peu chères (cf 46A-D).
- L'edge d'un solo n'est pas la vitesse (perdu d'avance vs HFT) mais la **discipline
  méthodologique** et l'**horizon** (jours-mois), où la concurrence est moins féroce.

## Définition du succès

Produire peu d'edges, mais réels et compris ; tuer vite et pas cher les mauvaises idées ;
bâtir une base de données et des protocoles réutilisables ; ne jamais confondre backtest et
vérité. Le succès se mesure à la **qualité du processus**, pas au nombre de stratégies.
