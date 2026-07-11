# Step 99 — Options / Vol-Surface Data Decision (no-fetch study)

> ⚠️ Étude **no-code / no-fetch** (connaissance + tarifs publics indicatifs). Aucun achat, aucun
> appel réseau. Décision de **budget**, pas de stratégie.

## Comparaison (détail : `step99_options_data_matrix.csv`)

| vendor | coût (indicatif) | historique | greeks | IV surface / skew | fit |
|---|---|---|---|---|---|
| **CBOE DataShop** | élevé (à la carte $100s-$1000s) | profond (SPX/VIX) | partiel | partiel/oui | options index officielles, cher |
| **ORATS** | $$ (~$100s-$1k+/mo) | ~2007+ | oui | **oui (lissée)** + earnings | MVP IV surface solide |
| **Polygon options** | **$ (~$29-199/mo)** | ~2014+ | calculés | dérivable | le moins cher, dev-friendly |
| **Tradier** | bas/gratuit (broker) | faible (pas d'archive) | temps réel | non | chaînes live only, **pas** historique |
| **ThetaData** | **$ (~$80-300/mo)** | ~2012+ | **oui (historiques)** | oui (EOD/tick) | **bas coût, greeks/IV historiques** |
| **OptionMetrics (IvyDB)** | **$$$$** (institutionnel) | **1996+** | oui (référence) | oui (complète) | benchmark, **trop cher maintenant** |

## Est-ce que ça vaut le budget *maintenant* ?

**Non, pas un gros budget tout de suite.** On vient de **fermer gratuitement** les deux lacunes
structurantes (proxy crédit long + régime reflation). La surface options a la **plus forte valeur**
(précurseurs de `volatility_shock` / `deleveraging` / `bubble_euphoria`), **mais** :
- on a déjà la **term structure** vol (VIX/VIX3M, gratuit) qui couvre une partie du signal ;
- payer se justifie seulement quand une **hypothèse d'edge** précise exige skew/gamma — pas avant.

## MVP viable (si/quand GO budget)

**Le moins cher qui livre les features voulues** : **ThetaData** ou **Polygon** (EOD, ~$80-200/mo).
**ORATS** si on veut une IV surface lissée + earnings prête à l'emploi. **OptionMetrics** = référence
mais réservé à une phase institutionnelle (hors budget actuel). **Tradier** = exclu (pas d'archive).

## Features exactes voulues AVANT de payer (à figer)

1. `skew_25d_spx` — IV put 25Δ − IV call 25Δ (peur du tail).
2. `iv_term_slope_spx` — IV 3M − IV 1M (complète VIX/VIX3M au niveau SPX).
3. `put_call_ratio` — volume et/ou OI (positionnement).
4. `gamma_exposure_proxy` (optionnel, plus tard) — nécessite la chaîne complète + OI.

**Principe** : définir ces features **et** une hypothèse d'edge testable **avant** tout paiement —
on n'achète pas une surface options « au cas où ».

## Décision

- **Maintenant** : ne pas payer. Continuer en read-only avec prix+macro+vol+breadth+crédit-proxy.
- **Prochain achat éventuel** : **ThetaData/Polygon EOD SPX/SPY** (skew + term + put/call) à faible
  coût, **sous GO budget + hypothèse d'edge écrite**. Éviter OptionMetrics tant qu'on n'est pas en
  phase institutionnelle.
