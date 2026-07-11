# Backtest Standards

_DRAFT_V1 — 2026-06-08. Les règles dures d'un backtest valide. Un backtest qui viole une
de ces règles est **invalide jusqu'à correction**, peu importe le résultat. Beaucoup de
ces points sont des leçons directes du legacy (verdicts 15.4 / 17.4)._

## 1. No lookahead
Aucune information non disponible à l'instant de décision n'entre dans le signal.
- Filing time, **pas** event/period date (un 10-Q connu T+30, pas à la clôture du trimestre).
- Close d'aujourd'hui non exécutable à l'open d'aujourd'hui ; décision sur t, exécution sur t+1.
- Pas de paramètres « optimaux » choisis avec la connaissance du futur de la fenêtre.

## 2. Survivorship bias
L'univers doit inclure les **morts** : delistings, faillites, halts, fusions, tickers
réutilisés.
- ⚠️ **Leçon legacy** : l'univers Alpaca « shortable+marginable » ne contient que des
  survivants de 2026 → biais haussier qui peut à lui seul fabriquer un edge long-only.
- Préférer un provider point-in-time (Norgate/CRSP) ou reconstruire l'univers historique.

## 3. Corporate actions
Splits, dividendes, spin-offs, fusions correctement appliqués.
- Total-return vs price-return explicite. (Legacy : dividendes non intégrés = biais
  baissier uniforme sur tous les candidats ET comparators — au moins cohérent, mais à
  corriger.)

## 4. Point-in-time data
Toute donnée fondamentale/macro/estimée doit refléter ce qui était **connu à la date**.
- Fundamentals : restatements exclus (utiliser des snapshots PIT).
- Macro : vintages ALFRED (le GDP publié ≠ révisé). Reporting lag respecté.

## 5. Transaction costs
Commissions/fees modélisés. Même faibles, ils s'accumulent avec le turnover.

## 6. Slippage
Écart prix décidé / prix exécuté modélisé en bps.
- ⚠️ **Leçon legacy** : passer de 5 à 10 bps amputait le Sharpe de 0,05-0,10. Tester la
  **sensibilité** au slippage, pas une valeur unique optimiste.

## 7. Borrow / short constraints
Pour tout short : coût d'emprunt, disponibilité (hard-to-borrow), risque de rappel,
règles d'uptick. Un short « gratuit » en backtest est faux.

## 8. Liquidity constraints
Taille de position vs ADV ; pas de fill au-delà d'une fraction du volume. Spread élevé
hors heures / small-caps / strikes lointains.

## 9. Regime splits
Découper et reporter par régime (bull/bear/plat, vol haute/basse, taux montants/descendants).
- ⚠️ **Leçon legacy** : fenêtre 2020-2026 dominée par le bull (1 seul vrai bear, 2022) ;
  COVID V-shape mal capté par tous les trend-followers. Un Sharpe global cache la
  dépendance au régime.

## 10. Parameter stability
La performance doit être **plate** autour des paramètres choisis, pas un pic isolé.
- Un optimum fragile (1 seul jeu de params marche) = overfit. Tester des plateaux, pas des sommets.

## 11. Turnover
Mesurer et reporter le turnover ; il pilote les coûts et la capacité. Un edge à très haut
turnover est fragile aux frictions.

## 12. Capacity
Estimer l'AUM max avant que l'impact ne tue l'edge. Un edge small-cap/illiquide a une
capacité faible (souvent une prime d'illiquidité déguisée).

## 13. Drawdown
Reporter max drawdown, durée, time-to-recover. Le maxDD d'un backtest est un **minorant
optimiste** (un seul tirage) ; le futur est généralement pire.

## 14. Tail risk
Examiner les queues, pas seulement la moyenne/variance.
- ⚠️ Pertinent pour tout profil **short-vol** (gains réguliers, pertes catastrophiques).
  Reporter skew, kurtosis, pire jour/semaine, expected shortfall.

## 15. Benchmark selection
Benchmark pertinent et **fixé avant** : buy-and-hold de l'asset, indice, stratégie naïve.
- ⚠️ **Leçon legacy** : un candidat qui « bat » en absolu mais a un DD supérieur au
  benchmark (B_qqq_or_gld : DD 30 % vs SPY 25 %) n'est meilleur que sur le risk-adjusted —
  le dire explicitement.

## 16. Multiple testing correction
Plus on teste d'hypothèses, plus on trouve de faux positifs.
- Budgéter les tests ; corriger (Bonferroni / Deflated Sharpe Ratio de Bailey & López de
  Prado) ; garder un OOS vierge. (Legacy : 80-95 variants par batch → exige une correction.)

## 17. Walk-forward
Le filtre principal : fenêtres glissantes train/test, ≥3 folds. Critère dur typique
**≥2/3 folds positifs** sur test. En dessous → KILL. (C'est ce qui a trié 7/10 candidats
en Phase 17.)

## 18. Live shadow period
Avant tout capital (même paper) : 30-60 jours de **shadow logging** des décisions en
temps réel, comparées à la réalité. Un backtest n'est pas une preuve live.

---

## Checklist de validité (à cocher avant de croire un résultat)

- [ ] No lookahead (filing/decision/execution times propres)
- [ ] Univers survivorship-free
- [ ] Corporate actions + total-return traités
- [ ] Données point-in-time (vintages/PIT)
- [ ] Coûts + slippage (avec sensibilité)
- [ ] Borrow/liquidité pour shorts et tailles
- [ ] Reporting par régime
- [ ] Stabilité des paramètres (plateau, pas pic)
- [ ] Turnover + capacité estimés
- [ ] Drawdown + tail risk reportés
- [ ] Benchmark fixé avant
- [ ] Correction multiple testing
- [ ] Walk-forward ≥2/3 folds
- [ ] Plan de shadow 30-60j

> Si une seule case manque, le résultat est `EXPLORATORY`, pas une preuve.
