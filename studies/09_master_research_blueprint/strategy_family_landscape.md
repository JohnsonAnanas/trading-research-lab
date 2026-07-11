# Strategy Family Landscape

_DRAFT_V1 — 2026-06-08. Le **terrain** des grandes familles de stratégie exploitables. On
**décrit**, on ne backteste pas. Par famille : mécanisme · données · horizon · pourquoi ça
pourrait marcher · risque clé · réaliste pour un solo ?_

## 1. Macro trend (trend-following / managed futures)
- **Mécanisme** : TS-momentum cross-asset (Moskowitz-Ooi-Pedersen 2012) ; suivre la tendance
  sur indices/taux/commodities/FX.
- **Données** : OHLCV multi-classes (gratuit). **Horizon** : semaines-mois.
- **Pourquoi** : anomalie la plus universelle ; convexité (gains en crises tendancielles).
- **Risque clé** : whipsaw en range ; momentum crashes ; V-shapes (lag).
- **Solo ?** : **OUI** — données gratuites, liquide, robuste. *Candidat prioritaire.*

## 2. Cross-asset momentum / risk premia harvesting
- **Mécanisme** : capter equity/term/credit/carry/VRP premia, pondérées par le risque.
- **Données** : prix multi-classes, taux, crédit, vol (gratuit). **Horizon** : mois.
- **Pourquoi** : primes structurelles, capacitaires, explicables.
- **Risque clé** : drawdowns corrélés en stress (toutes les primes souffrent ensemble).
- **Solo ?** : **OUI** — socle le plus solide. *Candidat prioritaire.*

## 3. Equity factors (value / quality / momentum / low-vol)
- **Mécanisme** : tri cross-sectionnel (Fama-French 2015 ; QMJ ; BAB ; Carhart).
- **Données** : OHLCV survivorship-free + fundamentals PIT (**payant**). **Horizon** : mois.
- **Pourquoi** : anomalies documentées multi-décennies.
- **Risque clé** : **survivorship** (exige données PIT) ; factor zoo / overfit ; crowding.
- **Solo ?** : **plus tard** (exige Norgate/CRSP + fundamentals PIT). Via ETF factor d'abord.

## 4. Volatility risk premium
- **Mécanisme** : vendre de la vol couverte (IV > RV en moyenne ; Bollerslev et al. 2009).
- **Données** : VIX term + options indices. **Horizon** : jours-semaines.
- **Pourquoi** : prime parmi les plus robustes.
- **Risque clé** : **queue** (short-vol nu = catastrophe) ; exécution options.
- **Solo ?** : **OUI avec prudence** (commencer indices, taille petite, couvert).

## 5. Earnings revisions
- **Mécanisme** : momentum de révision d'estimations (drift post-révision).
- **Données** : estimates PIT (**payant**), prix. **Horizon** : semaines.
- **Pourquoi** : facteur documenté.
- **Risque clé** : survivorship estimés ; coût data ; crowding.
- **Solo ?** : **plus tard** (data payante PIT requise).

## 6. ETF flows / positioning
- **Mécanisme** : flux forcés (rebalancing, hedging dealer/gamma) → mouvements mécaniques.
- **Données** : flux ETF, options OI/gamma, COT, short interest. **Horizon** : jours.
- **Pourquoi** : friction structurelle réelle.
- **Risque clé** : données retardées/estimées ; signal faible/bruité.
- **Solo ?** : **partiel** (gamma indices accessible ; flux estimables).

## 7. Sector leadership / breadth
- **Mécanisme** : rotation sectorielle + largeur de marché comme filtre de régime.
- **Données** : OHLCV sectoriel/ETF (gratuit). **Horizon** : semaines-mois.
- **Pourquoi** : leadership informe la santé d'une tendance.
- **Risque clé** : leadership lagging et bruité ; nombreuses définitions → data-snooping.
- **Solo ?** : **OUI** comme overlay/filtre, pas stratégie autonome.

## 8. Credit / rates regime
- **Mécanisme** : risk-on/off piloté par crédit (HY OAS) et courbe.
- **Données** : OAS, courbe, net liquidity (gratuit). **Horizon** : semaines.
- **Pourquoi** : le crédit précède l'equity stress (signal avancé).
- **Risque clé** : peu de vrais épisodes (peu d'observations) ; faux signaux.
- **Solo ?** : **OUI** comme méta-signal/overlay défensif.

## 9. Event-driven SEC (insider / filings)
- **Mécanisme** : signaux insiders/13F/filings.
- **Données** : EDGAR (gratuit). **Horizon** : jours-semaines.
- **Pourquoi** : conviction insider (faible).
- **Risque clé** : ⚠️ **réfuté en legacy single-name** ; 13F T+45 ; bruit 10b5-1.
- **Solo ?** : **non en signal primaire** ; contexte agrégé seulement.

## 10. Options skew / dispersion
- **Mécanisme** : structure de la vol (skew, term, dispersion index vs constituants).
- **Données** : IV surface (**payant/exigeant**). **Horizon** : jours-semaines.
- **Pourquoi** : positioning, prime de skew.
- **Risque clé** : données + modèle + queue.
- **Solo ?** : **plus tard** (exigeant).

## 11. Defensive allocation / tail hedging
- **Mécanisme** : réduire l'exposition (cash/duration/or) ou hedger la queue en stress.
- **Données** : régime (crédit/vol/liquidité). **Horizon** : semaines.
- **Pourquoi** : savoir *quand ne pas être exposé* est un edge (réduction DD).
- **Risque clé** : **coût de l'assurance** (whipsaw, drag en bull) — leçon legacy : les
  défensives systématiques ont mangé le CAGR sur 2021-2026.
- **Solo ?** : **OUI** comme overlay, calibré pour ne pas saigner en bull.

## 12. Liquidity-driven risk-on/off
- **Mécanisme** : net liquidity (WALCL−RRP−TGA), conditions financières → exposition.
- **Données** : FRED (gratuit). **Horizon** : semaines-mois.
- **Pourquoi** : driver macro de la liquidité globale.
- **Risque clé** : relation prix/liquidité **instable** ; définition non standard.
- **Solo ?** : **OUI** comme méta-signal (prudence sur la robustesse).

## Synthèse — où mettre l'effort

**Prioritaire (gratuit, robuste, liquide)** : macro trend (1), cross-asset risk premia (2),
VRP indices (4), credit/rates regime (8), defensive/liquidity overlay (11/12), sector
breadth comme filtre (7).
**Différé (payant requis)** : equity factors single-name (3), earnings revisions (5),
options skew (10).
**À éviter en primaire** : event-driven SEC single-name (9), stat-arb/HFT.
