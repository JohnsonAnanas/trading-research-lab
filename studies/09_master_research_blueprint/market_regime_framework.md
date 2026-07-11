# Market Regime Framework

_DRAFT_V1 — 2026-06-08. Un vrai modèle d'états de marché. Le régime est le **méta-signal** :
il conditionne quel edge/actif marche. Par régime : **causes · signaux précurseurs · données
à surveiller · gagnants/perdants · pièges · transitions**. Cadre descriptif (pas un
classifieur figé) ; à raffiner avec des données PIT (Step 47+)._

## Pourquoi un cadre de régimes

Le legacy a montré empiriquement que « B's real problem is risk-on choppy, not bears » et que
**le régime domine** : un même signal marche dans un régime et échoue dans un autre. Sans
carte des régimes, on confond edge et chance de régime.

## Les 12 régimes

### 1. Growth risk-on
- **Causes** : croissance solide, inflation contenue, liquidité ample.
- **Précurseurs** : breadth en hausse, crédit serré, vol basse.
- **Données** : equity momentum, HY OAS bas, VIX bas, courbe normale.
- **Gagnants** : growth/tech, small caps, HY. **Perdants** : cash, défensifs, or.
- **Pièges** : complaisance ; valorisations tendues. **Transition** → euphorie ou rates stress.

### 2. Broadening / cyclical
- **Causes** : reprise s'élargit aux cycliques/value.
- **Précurseurs** : rotation leadership growth→value, breadth s'élargit.
- **Données** : value vs growth, cycliques (XLI/XLE/IWM) vs tech.
- **Gagnants** : value, cycliques, énergie. **Perdants** : long-duration growth.
- **Pièges** : leadership lagging et bruité (legacy : angle mort cyclique). **Transition** → inflation.

### 3. Inflation / commodity
- **Causes** : surchauffe, chocs d'offre, hausse des matières premières.
- **Précurseurs** : breakevens en hausse, commodities, USD faible/fort selon cas.
- **Données** : T5YIE, DBC/énergie, CPI surprises.
- **Gagnants** : commodities, énergie, value, TIPS, or (réel-rates). **Perdants** : long-duration, obligations.
- **Pièges** : inflation persistante ≠ transitoire. **Transition** → rates stress.

### 4. Rates stress
- **Causes** : resserrement BC, hausse rapide des taux réels.
- **Précurseurs** : hausse DGS10/DGS2, vol des taux (MOVE).
- **Données** : courbe, real rates, vol obligataire.
- **Gagnants** : cash, value courte-duration. **Perdants** : growth/tech (longue duration), or parfois.
- **Pièges** : equity duration sous-estimée (2022). **Transition** → credit stress ou récession.

### 5. Credit stress
- **Causes** : peur du défaut, resserrement des conditions financières.
- **Précurseurs** : **élargissement HY OAS** (signal avancé), conditions financières (NFCI).
- **Données** : HY/IG OAS, NFCI/ANFCI, spreads bancaires.
- **Gagnants** : Treasuries, cash, USD. **Perdants** : HY, equity, small caps.
- **Pièges** : marquage retardé du crédit. **Transition** → liquidity stress / récession.

### 6. Liquidity stress
- **Causes** : assèchement de la liquidité (funding, dollar squeeze, déleveraging forcé).
- **Précurseurs** : SOFR/funding spreads, USD en hausse, net liquidity en baisse.
- **Données** : WALCL/RRP/TGA, SOFR, DXY, cross-currency basis.
- **Gagnants** : USD, Treasuries, cash. **Perdants** : *tout* le risque (corrélations → 1).
- **Pièges** : « corrélations → 1 » tue la diversification. **Transition** → volatility shock.

### 7. Volatility shock
- **Causes** : événement brutal, dé-hedging dealer (short gamma), liquidation.
- **Précurseurs** : spike VIX, term structure inversée (backwardation), skew extrême.
- **Données** : VIX/VIX9D, VVIX, dealer gamma, breadth de chute.
- **Gagnants** : long-vol/tail hedges, cash, Treasuries. **Perdants** : short-vol, levier.
- **Pièges** : vendre la vol au pire moment ; V-shape mal capté par trend-followers (lag SMA).
- **Transition** → recovery (rapide) ou recession (lente).

### 8. Recession
- **Causes** : contraction de l'activité, hausse du chômage.
- **Précurseurs** : inversion de courbe (avance 6-24m), HY OAS, PMI < 50, emploi.
- **Données** : courbe, crédit, emploi, earnings revisions négatives.
- **Gagnants** : Treasuries longues, défensifs, or. **Perdants** : cycliques, HY, small caps.
- **Pièges** : timing (délais longs/variables) ; « soft landing » vs « hard landing ».
- **Transition** → recovery.

### 9. Recovery
- **Causes** : assouplissement BC, creux du cycle franchi.
- **Précurseurs** : pentification de courbe, crédit qui se resserre, breadth qui rebondit.
- **Données** : courbe (bull steepening), HY OAS en baisse, PMI qui remonte.
- **Gagnants** : equity (early-cycle), small caps, HY, cycliques. **Perdants** : cash, défensifs.
- **Pièges** : faux départs ; rallyes de bear market. **Transition** → growth risk-on.

### 10. Sideways / choppy
- **Causes** : absence de tendance macro claire, équilibre offre/demande.
- **Précurseurs** : range, vol moyenne, leadership instable.
- **Données** : faible auto-corrélation, whipsaw.
- **Gagnants** : mean-reversion, vente de vol, carry. **Perdants** : trend-following (whipsaw).
- **Pièges** : **le pire pour le trend** (legacy : « risk-on choppy » = angle mort de B).
- **Transition** → n'importe quel régime directionnel.

### 11. Bubble / euphoria
- **Causes** : reflexivity, FOMO, levier, narratives.
- **Précurseurs** : breadth qui se rétrécit (leadership étroit), valorisations extrêmes, flux passifs.
- **Données** : concentration, valorisations, sentiment extrême, marge/levier.
- **Gagnants** : momentum/growth (tant que ça dure). **Perdants** : value, shorts (douloureux).
- **Pièges** : « rester solvable plus longtemps que le marché irrationnel ». **Transition** → deleveraging.

### 12. Deleveraging
- **Causes** : éclatement de bulle, marges, ventes forcées.
- **Précurseurs** : cassure des leaders, hausse de la vol, élargissement crédit.
- **Données** : breadth de chute, vol, crédit, flux sortants.
- **Gagnants** : cash, USD, Treasuries, long-vol. **Perdants** : actifs surévalués/leveraged.
- **Pièges** : « catch a falling knife ». **Transition** → recession ou recovery.

## Carte des transitions (typiques)

```
growth_risk_on → broadening → inflation/commodity → rates_stress → credit_stress
     ↑                                                                    ↓
  recovery ← recession ← deleveraging ← volatility_shock ← liquidity_stress
     ↑__________________ sideways/choppy (peut surgir partout) __________↓
  bubble/euphoria → deleveraging
```

## Implication pour le lab

Un **régime monitor** (read-only) doit classer l'état courant et surtout **détecter les
transitions** (le plus dur). Signaux précurseurs prioritaires : **HY OAS** (crédit),
**courbe** (récession), **VIX term structure** (vol), **net liquidity** (liquidité),
**breadth** (largeur). Cf [`infrastructure_implications.md`](infrastructure_implications.md).
