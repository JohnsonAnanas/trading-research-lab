# Instruments

_DRAFT_V1 — 2026-06-08. Pour chaque instrument : ce que c'est, ce qui fait bouger son
prix, sa liquidité, ses risques propres, les données nécessaires, et comment il peut
exprimer une thèse. On reste au niveau « ce qu'un quant doit avoir en tête avant de
choisir un véhicule »._

---

## Actions (single stock)

- **Ce que c'est** : part de propriété d'une entreprise ; claim résiduel sur les cash-flows.
- **Ce qui bouge le prix** : earnings & révisions d'estimations, guidance, flux/positioning,
  facteurs (value/momentum/quality), bêta marché, news idiosyncratiques, M&A.
- **Liquidité** : très variable (mega-cap profonde, small-cap fine). Spread, ADV, impact à
  surveiller.
- **Risques propres** : idiosyncratique (gap earnings, fraude, dilution), borrow cher au
  short, halts, corporate actions.
- **Données nécessaires** : OHLCV ajusté splits/dividendes, fundamentals point-in-time,
  estimates/revisions, float, short interest, calendrier earnings.
- **Exprime une thèse** : cross-sectional factor, stock-picking événementiel, pair trade.
  ⚠️ Legacy : single-name long-only daily US s'est révélé un edge structurel rare.

## ETF

- **Ce que c'est** : panier coté répliquant un indice/secteur/facteur/classe d'actifs.
- **Ce qui bouge le prix** : la NAV du sous-jacent + flux de création/rachat ; quasi pas
  d'idiosyncratique (sauf ETF de niche).
- **Liquidité** : double (secondaire sur l'ETF + primaire via AP sur le sous-jacent). Les
  gros ETF (SPY, QQQ, GLD…) sont parmi les instruments les plus liquides au monde.
- **Risques propres** : tracking error, frais, fermeture d'ETF de niche, premium/discount,
  illiquidité du sous-jacent en stress (bond ETFs 2020).
- **Données nécessaires** : OHLCV, AUM & flux, holdings, frais, term structure si dérivés.
- **Exprime une thèse** : vue macro/sectorielle/factor « propre », allocation tactique,
  vol-targeting, hedging. ⚠️ Legacy : facile d'y redécouvrir du bêta — exiger une
  surperformance risk-adjusted nette de coûts.

## Futures

- **Ce que c'est** : contrat à terme standardisé (indices, taux, commodities, FX, vol).
- **Ce qui bouge le prix** : le spot du sous-jacent + **cost of carry** (taux, dividendes,
  stockage) ; la term structure (contango/backwardation) crée un **roll yield**.
- **Liquidité** : excellente sur les contrats phares (ES, NQ, ZN, CL, GC), avec levier
  intégré (margin).
- **Risques propres** : levier → appels de marge, roll/expiry, gap overnight, term
  structure adverse (roll cost), saisonnalité (commodities).
- **Données nécessaires** : continuous contracts ajustés du roll, term structure complète,
  marges, calendrier d'expiry, COT positioning.
- **Exprime une thèse** : macro directionnelle efficiente (capital-efficient), trend
  cross-asset, carry (roll), hedging de portefeuille.

## Options

- **Ce que c'est** : droit (non obligation) d'acheter (call) / vendre (put) à un strike
  avant/à expiry. Exposition **non linéaire**.
- **Ce qui bouge le prix** : spot (delta), volatilité implicite (vega), temps (theta),
  taux (rho), et la convexité (gamma). On trade autant la **vol** que la direction.
- **Liquidité** : concentrée sur indices/mega-caps et échéances proches ; se raréfie loin
  du money et loin dans le temps. Spreads larges hors ATM.
- **Risques propres** : **risque de queue** (short vol = ramasser des centimes devant un
  rouleau compresseur), pin risk, assignation, décroissance theta, modèle (smile/skew).
- **Données nécessaires** : chaînes complètes (strikes × expiries), IV surface, greeks,
  open interest, volume, dividendes & taux pour le pricing.
- **Exprime une thèse** : **volatility risk premium** (vente de vol couverte), vues sur la
  forme de la distribution (skew/dispersion), hedging tail asymétrique, expression à
  risque défini.

## Obligations / taux (bonds & rates)

- **Ce que c'est** : titres de dette (souverains, corporate) ; prix inverse du rendement.
- **Ce qui bouge le prix** : niveau & forme de la courbe des taux, inflation anticipée,
  politique des banques centrales, **credit spread** (pour le corporate), liquidité.
- **Liquidité** : très bonne sur souverains (UST), plus fine sur corporate ; souvent OTC
  (préférer ETF/futures pour l'accès).
- **Risques propres** : duration (sensibilité aux taux), convexité, défaut/crédit,
  liquidité en stress, inflation.
- **Données nécessaires** : courbe des taux (par maturité), spreads de crédit (IG/HY),
  inflation breakevens, calendrier banques centrales.
- **Exprime une thèse** : régime macro, duration timing, risk-on/off (credit), carry.
  Souvent utilisé en **contexte/signal** même quand on ne les trade pas directement.

## FX (devises)

- **Ce que c'est** : taux de change relatif entre deux économies/taux.
- **Ce qui bouge le prix** : différentiels de taux (carry), flux commerciaux & capitaux,
  politique monétaire relative, risk-on/off, intervention.
- **Liquidité** : la plus profonde du monde sur les majeures (EURUSD…), 24/5.
- **Risques propres** : sensibilité macro/politique, sauts sur banques centrales,
  asymétrie carry (gains lents, pertes brutales en stress).
- **Données nécessaires** : spot, forwards/swap points, différentiels de taux, positioning.
- **Exprime une thèse** : carry, trend, value (PPP), proxy risk-on/off cross-asset.

---

## Grille de choix (quel véhicule pour quelle thèse ?)

| Thèse | Véhicule naturel | Pourquoi |
|---|---|---|
| Vue macro directionnelle | Futures / ETF indice | Liquide, capital-efficient, propre |
| Prime de vol | Options (vente couverte) | Seul véhicule de la VRP |
| Régime / risk-on-off | Taux, crédit, FX (signal) + ETF (trade) | Les taux/crédit informent, les ETF exécutent |
| Factor cross-sectional | Panier d'actions ou ETF factor | Diversifie l'idiosyncratique |
| Événementiel daté | Action single-name ou option | Réaction localisée |
| Hedging de queue | Options OTM / futures | Convexité / liquidité |

**Règle** : choisir l'instrument **le plus liquide** qui exprime fidèlement la thèse, et
toujours chiffrer coûts/capacité avant de s'engager (cf
[`../03_research_protocol/backtest_standards.md`](../03_research_protocol/backtest_standards.md)).
