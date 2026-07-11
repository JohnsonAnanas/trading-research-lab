# Edge Taxonomy

_DRAFT_V1 — 2026-06-08. Classement des familles d'edges. Par famille : **intuition · données ·
horizon · capacité · concurrence · risques · exemples · difficulté**. Un edge sans mécanisme
nommé dans l'une de ces familles est suspect par défaut._

## 1. Risk premia (primes de risque) — **socle**
- **Intuition** : rémunération d'un risque que d'autres ne veulent pas porter (equity, term,
  credit, carry, VRP, liquidity).
- **Données** : prix multi-classes, taux, crédit, vol.
- **Horizon** : semaines-années. **Capacité** : très élevée. **Concurrence** : forte mais la
  prime persiste (compensation, pas arbitrage).
- **Risques** : drawdowns sévères en stress (c'est *pour ça* qu'elles paient).
- **Exemples** : equity premium ; carry (Koijen et al. 2018) ; VRP (Bollerslev et al. 2009).
- **Difficulté** : faible-moyenne (les capter proprement, net de coûts, sans sur-risque).

## 2. Behavioral (comportemental)
- **Intuition** : biais cognitifs systématiques (sous/sur-réaction, herding, disposition).
- **Données** : prix, earnings, sentiment, flows.
- **Horizon** : jours-mois. **Capacité** : moyenne. **Concurrence** : forte (bien connu).
- **Risques** : érosion par l'arbitrage ; régime-dependent.
- **Exemples** : momentum (Jegadeesh-Titman 1993) ; PEAD (post-earnings drift).
- **Difficulté** : moyenne.

## 3. Structural (contraintes)
- **Intuition** : contraintes réglementaires/mandats forcent des comportements sous-optimaux.
- **Données** : positioning, mandats, contraintes de levier.
- **Horizon** : variable. **Capacité** : moyenne-élevée. **Concurrence** : moyenne.
- **Risques** : la contrainte peut disparaître (changement réglementaire).
- **Exemples** : Betting-Against-Beta (Frazzini-Pedersen 2014 : contraintes de levier →
  surprime du high-beta) ; effets de rebalancing index/ETF.
- **Difficulté** : moyenne.

## 4. Informational (information)
- **Intuition** : information non encore incorporée (mais légale et publique).
- **Données** : filings, estimates/révisions, news.
- **Horizon** : jours-semaines. **Capacité** : faible-moyenne. **Concurrence** : très forte.
- **Risques** : vitesse (perdu vs pros) ; coûts data ; faible signal sur single-name.
- **Exemples** : earnings revisions ; insider Form 4 (faible — réfuté en legacy single-name).
- **Difficulté** : élevée.

## 5. Liquidity (liquidité)
- **Intuition** : rémunération pour fournir de la liquidité / porter de l'illiquide.
- **Données** : spread, ADV, flows, stress.
- **Horizon** : intraday-semaines. **Capacité** : faible (capacité = ennemi). **Concurrence** : forte.
- **Risques** : se paie cash en crise ; infra exigeante.
- **Exemples** : prime d'illiquidité (Amihud 2002) ; mean-reversion court terme.
- **Difficulté** : élevée (intraday) / moyenne (prime d'illiquidité lente).

## 6. Flow-driven (flux)
- **Intuition** : flux *forcés* (rebalancing, marges, hedging dealer) → mouvements mécaniques.
- **Données** : ETF flows, options OI/gamma, COT, short interest.
- **Horizon** : jours. **Capacité** : moyenne. **Concurrence** : forte.
- **Risques** : données retardées/estimées ; « crowded » peut le rester.
- **Exemples** : dealer gamma autour des OPEX ; flux de rebalancing.
- **Difficulté** : moyenne-élevée.

## 7. Macro regime
- **Intuition** : le régime macro conditionne *quel* edge/actif marche.
- **Données** : taux, crédit, liquidité, inflation, vol.
- **Horizon** : semaines-mois. **Capacité** : élevée. **Concurrence** : moyenne.
- **Risques** : régimes rares (peu d'observations), transitions bruyantes, délais variables.
- **Exemples** : risk-on/off via crédit/liquidité ; overlay défensif.
- **Difficulté** : moyenne (méta-signal modulateur plus que stratégie autonome).

## 8. Volatility
- **Intuition** : VRP + structure de la vol (skew, term, gamma).
- **Données** : VIX term structure, options chains, IV surface.
- **Horizon** : jours-semaines. **Capacité** : moyenne. **Concurrence** : forte (pros).
- **Risques** : queue (short-vol), exécution options, modèle.
- **Exemples** : vente de vol couverte ; dispersion ; tail hedging (côté acheteur).
- **Difficulté** : élevée (données + risque de queue).

## 9. Event-driven
- **Intuition** : événements datés à réaction comportementale (earnings, M&A, index inclusion).
- **Données** : calendriers, surprises, filings.
- **Horizon** : jours-semaines. **Capacité** : moyenne. **Concurrence** : forte.
- **Risques** : crowding (PEAD érodé), coûts/turnover, données.
- **Exemples** : PEAD ; drift post-révision d'estimations.
- **Difficulté** : moyenne-élevée.

## 10. Statistical (stat-arb)
- **Intuition** : relations statistiques (cointégration, pairs, mean-reversion).
- **Données** : prix haute qualité, cross-section large.
- **Horizon** : intraday-jours. **Capacité** : faible-moyenne. **Concurrence** : féroce.
- **Risques** : **overfitting/data-snooping** (le piège n°1), rupture de relation, coûts.
- **Exemples** : pairs trading ; PCA residual reversion.
- **Difficulté** : très élevée (overfit, infra).

## 11. Execution / microstructure
- **Intuition** : edge dans l'exécution (impact, timing, order flow).
- **Données** : tick, order book.
- **Horizon** : sub-seconde-minutes. **Capacité** : faible. **Concurrence** : HFT.
- **Risques** : infra/latence ; perdu d'avance pour un solo.
- **Exemples** : market making, latency arb.
- **Difficulté** : hors portée (à éviter pour ce lab).

## Lecture stratégique (priorisation pour ce lab)

| Rang | Famille | Pourquoi prioritaire |
|---|---|---|
| 1 | Risk premia (1) | Structurel, capacitaire, gratuit en données |
| 2 | Macro regime (7) | Méta-signal qui module tout |
| 3 | Volatility / VRP (8) | Prime robuste, données peu chères (VIX) |
| 4 | Momentum/trend (2, cross-asset) | Universel, liquide |
| 5 | Flow/positioning (6) | Court terme, données accessibles |
| 6 | Factor premia value/quality/low-vol (1/3) | Documentés, robustes |
| 7 | Event-driven revisions (4/9) | Documenté, modéré |
| — | Stat-arb (10) / microstructure (11) | **À éviter** (overfit / HFT) pour un solo |

> Convergence avec [`../05_experiment_backlog/research_axes_backlog.md`](../05_experiment_backlog/research_axes_backlog.md) : focus
> macro/régime, cross-asset, vol, trend sur instruments liquides ; single-name/stat-arb/HFT
> déprioritisés.
