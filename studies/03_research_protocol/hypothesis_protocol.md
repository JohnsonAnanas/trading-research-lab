# Hypothesis Protocol

_DRAFT_V1 — 2026-06-08. Le cycle de vie d'une idée, de l'observation à la promotion
éventuelle. Chaque hypothèse suit ce protocole ; pas de raccourci. S'articule avec
[`edge_validation_gates.md`](edge_validation_gates.md) (les niveaux) et
[`backtest_standards.md`](backtest_standards.md) (les règles dures)._

## Le cycle (13 étapes)

1. **Observation** — un fait de marché intrigue (anomalie, régularité, friction). On le
   décrit en une phrase, sans encore parler de stratégie.
2. **Formulation de thèse** — *pourquoi* ce fait existerait-il ? Un mécanisme économique
   (prime de risque, contrainte structurelle, biais comportemental, flux forcé). **Pas de
   mécanisme crédible = pas de thèse.**
3. **Données nécessaires** — quelles données révèlent la thèse ? Sont-elles point-in-time,
   accessibles, peu biaisées ? (cf [`../02_data_map/data_source_map.md`](../02_data_map/data_source_map.md))
4. **Hypothèse falsifiable** — énoncer une prédiction **chiffrée et réfutable** :
   « le signal X produit un rendement risk-adjusted positif net de coûts sur l'univers U,
   horizon H, et survit à un walk-forward 2/3 folds ». On écrit aussi **ce qui la
   casserait**.
5. **Design du test** — univers, horizon, règle d'entrée/sortie, sizing, rebalance,
   fenêtres in/out-of-sample **définies à l'avance** (pas après avoir vu les résultats).
6. **Benchmark** — choisi **avant** de voir le P&L : buy-and-hold de l'asset, indice,
   et/ou stratégie naïve. (Leçon legacy : +97 % ne veut rien dire sans le +27 % de SPY.)
7. **Coûts / slippage / liquidité** — modèle de frictions explicite (bps, spread, impact,
   borrow) intégré dès le premier run, pas en post-traitement.
8. **In-sample** — premier test sur la fenêtre de discovery. Objectif : le signal
   existe-t-il *du tout* ? Résultat tagué `EXPLORATORY`.
9. **Out-of-sample** — test sur une fenêtre **jamais vue** en discovery. C'est le premier
   vrai filtre. Un gros écart in/out (cf legacy : gap 86 pts) = drapeau rouge.
10. **Walk-forward** — fenêtres glissantes train/test (≥3 folds). Critère dur typique :
    **≥2/3 folds positifs** sur test. C'est le filtre principal du legacy (7/10 candidats
    KEEP vs KILL en Phase 17). En dessous → KILL.
11. **Stress regimes** — comportement en bull, bear, plat, choc de vol, choc de taux. Un
    edge qui ne tient que dans un régime est étiqueté régime-dependent (≠ tué, mais cadré).
12. **Paper observation (shadow)** — log des décisions en temps réel, **sans capital**,
    30-60 jours minimum. On compare l'allocation/le P&L théorique à la réalité live.
13. **Promotion éventuelle** — seulement si toutes les étapes passent : montée de gate
    (cf [`edge_validation_gates.md`](edge_validation_gates.md)). La plupart des idées
    s'arrêtent avant — c'est le but.

> **Asymétrie clé** : on conçoit chaque étape pour pouvoir **échouer vite et pas cher**.
> Tuer une idée à l'étape 9 coûte des minutes ; la découvrir fausse après capital coûte
> beaucoup plus.

## Template d'hypothèse

À copier pour chaque nouvelle idée (un fichier par thèse dans un futur
`studies/06_theses/` ou équivalent) :

```yaml
thesis_id:            # ex. TH-2026-001
narrative:           # 1-2 phrases: le fait observé et la story
mechanism:           # POURQUOI ça marcherait (prime de risque / contrainte / biais / flux)
expected_behavior:   # ce qu'on devrait voir si la thèse est vraie (chiffré)
data_needed:         # familles de données + point-in-time requis
universe:            # actifs concernés (+ comment éviter le survivorship)
horizon:             # intraday / jours / semaines / mois
benchmark:           # défini AVANT de voir le P&L
invalidation_rule:   # ce qui réfute la thèse (le test qui doit pouvoir échouer)
risks:               # ce qui peut mal tourner (régime, capacité, données)
expected_failure_modes:  # comment on s'attend à ce qu'elle meure si elle meurt
status:              # IDEA / THESIS / DATA_READY / ... (cf edge_validation_gates.md)
```

## Règles d'usage du template

- **`mechanism` et `invalidation_rule` sont obligatoires.** Une thèse sans mécanisme ni
  règle d'invalidation est rejetée d'emblée (c'est du data-mining).
- **`benchmark` est figé avant le test.** Le changer après coup pour flatter le résultat
  est interdit.
- **`expected_failure_modes`** force l'humilité : on prédit *comment* l'idée mourra. Si
  elle meurt exactement comme prévu, on a appris ; si elle meurt autrement, on a appris
  davantage.
- Chaque transition de `status` doit citer la **preuve** qui la justifie (un rapport, des
  chiffres), pas une intuition.

## Anti-patterns (interdits)

- Lancer N backtests puis garder le meilleur et lui inventer une thèse après coup.
- Élargir la fenêtre / changer l'univers / re-tuner après un échec OOS sur les **mêmes**
  données.
- Regarder le P&L avant d'avoir fixé benchmark et coûts.
- Promouvoir un candidat « parce que la courbe est belle » sans walk-forward ni mécanisme.
