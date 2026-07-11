# Validation Philosophy

_DRAFT_V1 — 2026-06-08. Comment on valide un edge. C'est la **discipline** qui distingue la
recherche de la chasse au paramètre. Aligné sur [`../03_research_protocol/`](../03_research_protocol/)
et les gates [`../03_research_protocol/edge_validation_gates.md`](../03_research_protocol/edge_validation_gates.md)._

## Principes non négociables

1. **Hypothèse falsifiable AVANT le test.** On écrit le mécanisme, la prédiction chiffrée et
   *ce qui réfuterait l'idée* avant de toucher aux données de test. Pas de thèse inventée
   après coup.
2. **Données point-in-time.** `known_at` partout ; vintages pour les révisables ; univers
   survivorship-free. Sans PIT, le résultat est invalide (lookahead).
3. **Train/test temporel.** In-sample (découverte) → out-of-sample (jamais vu) → walk-forward
   (≥3 folds, ≥2/3 positifs). Cross-validation **purged/embargoed** (López de Prado 2018) pour
   éviter la fuite temporelle.
4. **Régimes multiples.** Reporter la perf **par régime** (bull/bear/plat, vol haute/basse,
   taux/crédit). Un edge mono-régime est cadré, pas validé.
5. **Coûts & capacité.** Net de slippage/spread/commission, avec **sensibilité** (5/10/25 bps)
   et turnover ; estimer la capacité. Un edge qui meurt sous coûts n'est pas un edge.
6. **Stress tests.** Comportement dans les pires fenêtres (2008/2020/2022), queues, pire
   jour/semaine, expected shortfall.
7. **Correction multiple-testing.** Budgéter les essais ; **Deflated Sharpe** (Bailey-López de
   Prado 2014) ; garder un OOS vierge. Tester N stratégies et garder la meilleure = faux
   positif quasi garanti (Harvey-Liu-Zhu 2016 : 382 facteurs, la plupart fragiles).
8. **Paper = sandbox tardif.** Le shadow/paper observe les décisions en temps réel **sans
   capital**, 30-60j, *après* la robustesse — pas avant, pas comme centre de gravité.
9. **Aucun passage au capital sans preuves.** Chaîne complète de gates + **GO humain** tracé.

## Le cycle (rappel)

```
IDEA → THESIS(mécanisme + invalidation) → DATA_READY(PIT) → BACKTEST(in/out + coûts)
     → ROBUSTNESS(walk-forward + régimes + multiple-testing) → SHADOW(live no-capital)
     → PAPER(broker paper) → CAPITAL(GO humain)   ↘ RETIRED (à tout moment, documenté)
```

## Posture face à un « beau » résultat

Un résultat spectaculaire (gros gap test≫train, Sharpe > 2, courbe trop lisse) déclenche une
**suspicion accrue**, pas de l'enthousiasme. Première question : « **par quel biais ce chiffre
pourrait-il être faux ?** » (survivorship, lookahead, overfit, régime unique, coûts ignorés,
multiple testing). On essaie de **casser** l'idée avant de l'aimer.

## Asymétrie de coût

Tuer une idée à l'étape OOS coûte des minutes ; promouvoir un faux edge en capital coûte cher.
On conçoit chaque test pour **échouer vite et pas cher** (leçon legacy : Phase 13 = 33h pour 0
signal ; Phase 15 = 35 min pour trancher).

## Le KILL est une victoire

~90 % des idées doivent finir **RETIRED**, et chaque KILL est documenté (pourquoi : régime,
overfit, coûts, données). Un échec documenté évite de re-tester l'impasse et nourrit la base
de connaissance. Cf [`what_not_to_do.md`](what_not_to_do.md).
