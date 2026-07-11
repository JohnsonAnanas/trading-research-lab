# Market Mechanics

_DRAFT_V1 — 2026-06-08. Notions de base que le lab doit manier sans hésitation. Format
par notion : **définition → formule (si utile) → interprétation → usage trading →
piège courant**. Référence de travail, pas un cours exhaustif._

---

## Rendement simple vs log return
- **Déf** : simple `r = P_t/P_{t-1} − 1` ; log `ℓ = ln(P_t/P_{t-1})`.
- **Formule** : `ℓ = ln(1 + r)`. Les log returns **s'additionnent** dans le temps ;
  les simples se **composent** (multiplient).
- **Interprétation** : log ≈ simple pour petits mouvements ; divergent pour gros.
- **Usage** : agréger/annualiser, modèles gaussiens, sommes temporelles.
- **Piège** : moyenner des rendements simples puis annualiser surestime (≠ CAGR).

## Compounding (capitalisation)
- **Déf** : réinvestissement des gains ; croissance multiplicative.
- **Formule** : `CAGR = (V_fin/V_init)^(1/années) − 1`.
- **Interprétation** : c'est le **rendement géométrique** réellement réalisé, pas la
  moyenne arithmétique.
- **Usage** : seule mesure honnête de performance long terme.
- **Piège** : la volatility drag — `géométrique ≈ arithmétique − σ²/2`. Plus c'est
  volatil, plus le composé décroche de la moyenne.

## Volatility
- **Déf** : dispersion des rendements. **Realized** (historique) vs **implied** (extraite
  des options).
- **Formule** : `σ_annuel = σ_daily × √252`.
- **Interprétation** : mesure de risque la plus utilisée ; clusterise (GARCH).
- **Usage** : position sizing, vol-targeting, pricing d'options, détection de régime.
- **Piège** : la vol n'est pas le risque (elle ignore l'asymétrie et les queues) ;
  √252 suppose i.i.d., faux en pratique.

## Drawdown
- **Déf** : perte depuis le dernier sommet (high-water mark).
- **Formule** : `DD_t = V_t/max_{s≤t}V_s − 1` ; max drawdown = le pire.
- **Interprétation** : douleur réelle et **path-dependent** ; ce qui fait abandonner.
- **Usage** : dimensionner le risque, Calmar (CAGR/maxDD), stops.
- **Piège** : le maxDD d'un backtest est un minorant optimiste (un seul tirage) ; le
  vrai DD futur est généralement pire.

## Correlation
- **Déf** : co-mouvement linéaire normalisé `ρ ∈ [−1,1]`.
- **Formule** : `ρ = cov(X,Y)/(σ_X σ_Y)`.
- **Interprétation** : base de la diversification.
- **Usage** : construction de portefeuille, hedging, détection de régime.
- **Piège** : **instable et non stationnaire** ; les corrélations → 1 en crise (quand on
  en a le plus besoin) ; ne capture pas le non-linéaire.

## Beta
- **Déf** : sensibilité d'un actif au marché.
- **Formule** : `β = cov(r_i, r_m)/var(r_m)` (pente de la régression).
- **Interprétation** : combien on bouge quand le marché bouge de 1 %.
- **Usage** : hedging, séparer alpha/bêta, neutralité marché.
- **Piège** : **redécouvrir du bêta et l'appeler alpha** (leçon legacy B_qqq_or_gld). Un
  edge doit survivre net du bêta.

## Factor exposure
- **Déf** : sensibilité à des facteurs systématiques (value, momentum, quality, size,
  low-vol, term, credit…).
- **Formule** : `r_i = α + Σ β_k F_k + ε` (modèle multi-facteurs).
- **Interprétation** : la perf vient surtout de l'exposition à des primes connues.
- **Usage** : attribution, neutralisation, recherche de **vrai** alpha résiduel.
- **Piège** : un « edge » qui n'est que du momentum déguisé n'est pas nouveau ; toujours
  régresser sur les facteurs avant de crier à l'alpha.

## Trend / Momentum
- **Déf** : persistance des rendements. **Time-series** (un actif vs lui-même) et
  **cross-sectional** (actifs entre eux).
- **Formule** : signal type `sign(P_t − SMA_n)` ou rendement passé sur 3-12 mois.
- **Interprétation** : prime/anomalie la plus universelle (Moskowitz et al. 2012).
- **Usage** : trend-following, vol-target + trend filter (cf legacy D_qqq_..._tf).
- **Piège** : **régime-dependent** (momentum crashes lors des retournements brutaux) ;
  whipsaw en marché plat ; lag des moyennes mobiles (COVID V-shape mal capté).

## Mean reversion
- **Déf** : tendance au retour vers une moyenne.
- **Formule** : z-score `(P − μ)/σ`, demi-vie via Ornstein-Uhlenbeck.
- **Interprétation** : marche en range/stress court terme, échoue en tendance.
- **Usage** : oversold-in-uptrend, pairs, fade des excès intraday.
- **Piège** : « catch a falling knife » ; une moyenne mobile n'est pas un fair value ;
  opposé exact du momentum → savoir quel régime on est.

## Valuation multiple
- **Déf** : prix relatif à une mesure fondamentale (P/E, EV/EBITDA, P/B).
- **Interprétation** : cher/pas cher relatif ; ancre de long terme.
- **Usage** : value factor, mean-reversion fondamentale, filtre qualité.
- **Piège** : value trap (pas cher pour une raison) ; multiples sensibles aux taux ;
  comparabilité sectorielle.

## Discount rate
- **Déf** : taux auquel on actualise les cash-flows futurs.
- **Formule** : `PV = Σ CF_t/(1+r)^t`.
- **Interprétation** : quand `r` monte, le PV baisse — surtout pour les cash-flows
  lointains (growth/tech).
- **Usage** : comprendre la sensibilité actions/taux, rotations growth↔value.
- **Piège** : ignorer que le **régime de taux** repricie des classes entières (2022).

## Equity duration
- **Déf** : sensibilité du prix d'une action à une variation du discount rate (analogie
  obligataire).
- **Interprétation** : growth = longue duration (très sensible aux taux) ; value = courte.
- **Usage** : expliquer pourquoi la tech sur/sous-performe selon les taux.
- **Piège** : sous-estimer cette sensibilité dans les régimes de taux mouvants.

## Yield curve
- **Déf** : rendements souverains par maturité.
- **Interprétation** : pente (10y−2y) = anticipations croissance/inflation ;
  **inversion** = signal récession classique.
- **Usage** : régime macro, duration timing, contexte risk-on/off.
- **Piège** : les délais sont longs et variables ; une inversion n'est pas un timing.

## Credit spread
- **Déf** : surcroît de rendement corporate vs souverain de même maturité.
- **Interprétation** : prix du risque de défaut + prime de liquidité ; **thermomètre du
  risque** (HY spreads explosent avant/pendant les stress).
- **Usage** : régime risk-on/off, filtre défensif, signal avancé d'equity stress.
- **Piège** : illiquidité en crise fausse les niveaux ; lag de marquage.

## Liquidity premium
- **Déf** : rémunération exigée pour détenir un actif difficile à vendre.
- **Interprétation** : explique une partie des rendements (small-cap, HY, niche).
- **Usage** : comprendre d'où vient un « edge » (souvent une prime d'illiquidité cachée).
- **Piège** : se paie cash le jour où on doit vendre en stress ; capacité limitée.

## Volatility risk premium (VRP)
- **Déf** : l'implied vol dépasse en moyenne la realized vol.
- **Formule** : `VRP ≈ IV² − RV²` (variance).
- **Interprétation** : les acheteurs d'assurance (puts) sur-paient ; les vendeurs de vol
  encaissent une prime structurelle.
- **Usage** : l'une des primes les plus robustes et documentées (vente de vol couverte).
- **Piège** : profil **short-vol = gains réguliers, pertes catastrophiques** (queue) ;
  jamais nu.

## Skew
- **Déf** : asymétrie de la distribution implicite (puts OTM plus chers que calls OTM en
  actions).
- **Interprétation** : prix de la peur du crash ; demande d'assurance baissière.
- **Usage** : signal de positioning/sentiment, dispersion, structuration.
- **Piège** : confondre skew (forme) et niveau de vol ; le smile bouge.

## Gamma (dealer gamma)
- **Déf** : convexité du delta ; le **dealer positioning** en gamma module la stabilité.
- **Interprétation** : dealers **long gamma** → ils vendent les hausses/achètent les
  baisses (stabilisant) ; **short gamma** → ils amplifient (déstabilisant).
- **Usage** : anticiper compression/expansion de vol intraday autour d'expiries (OPEX).
- **Piège** : estimations de gamma exposure bruitées/propriétaires ; effet réel mais dur
  à mesurer proprement.

## Flows
- **Déf** : flux d'achat/vente (ETF creations/redemptions, rebalancing, marges, hedging).
- **Interprétation** : flux **forcés** = mouvements mécaniques prévisibles à court terme.
- **Usage** : timing court terme, événements de rebalancing index/ETF.
- **Piège** : données souvent retardées/estimées ; ne pas confondre flux et conviction.

## Positioning
- **Déf** : où sont positionnés les acteurs (COT, short interest, options OI, sondages).
- **Interprétation** : positionnement extrême = carburant pour un mouvement inverse
  (squeeze, capitulation).
- **Usage** : contrarian aux extrêmes, gestion du risque de foule.
- **Piège** : « crowded » peut le rester longtemps ; données en différé.

## Reflexivity
- **Déf** (Soros) : les prix influencent les fondamentaux qu'ils sont censés refléter
  (boucle de rétroaction).
- **Interprétation** : bulles et krachs s'auto-renforcent ; perception → réalité → perception.
- **Usage** : comprendre les régimes auto-entretenus (narratives, flux passifs).
- **Piège** : difficile à modéliser/tester ; sert de cadre mental, pas de signal direct.

---

## Notions transverses à toujours garder

- **Stationnarité** : presque rien n'est stationnaire ; un edge mesuré sur une fenêtre
  peut disparaître sur une autre (régime).
- **Risk-adjusted > absolu** : Sharpe, Sortino, Calmar avant le rendement brut.
- **Path dependency** : l'ordre des rendements compte (drawdowns, marges, psychologie).
- **Capacité** : tout edge a une taille au-delà de laquelle l'impact le tue.
