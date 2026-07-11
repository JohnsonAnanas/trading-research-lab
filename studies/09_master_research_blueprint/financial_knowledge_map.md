# Financial Knowledge Map

_DRAFT_V1 — 2026-06-08. Carte des notions éco/finance à maîtriser. Format par notion :
**définition · formule (si utile) · pourquoi c'est important · comment ça se voit dans les
données · erreurs classiques**. Références complètes dans
[`../../reports/step47_research_source_bibliography.md`](../../reports/step47_research_source_bibliography.md)._

## A. Marchés & efficience

### Efficient Market Hypothesis (EMH)
- **Déf** : les prix incorporent l'information disponible (formes faible/semi-forte/forte, Fama 1970).
- **Pourquoi** : le cadre de référence — tout edge est une déviation *locale* et *temporaire* de l'EMH.
- **Données** : difficulté persistante à battre un benchmark net de coûts.
- **Erreur** : la traiter comme vraie (pas d'edge possible) OU fausse (edges partout). La
  réalité : marchés *largement* efficients, inefficiences *marginales*, capacitaires, érodées
  par l'arbitrage.

### Behavioral finance
- **Déf** : biais cognitifs systématiques (ancrage, sur/sous-réaction, disposition, herding ;
  Kahneman-Tversky 1979).
- **Pourquoi** : source des edges *comportementaux* (momentum, PEAD, sentiment).
- **Données** : sous-réaction aux earnings (drift), sur-réaction aux extrêmes.
- **Erreur** : invoquer un biais *post hoc* pour justifier n'importe quelle corrélation.

### Reflexivity (Soros 1987)
- **Déf** : les prix influencent les fondamentaux qu'ils sont censés refléter (boucle).
- **Pourquoi** : explique bulles/krachs auto-entretenus, flux passifs, narratives.
- **Données** : régimes auto-renforçants ; corrélation prix→flux→prix.
- **Erreur** : non testable directement — cadre mental, pas signal.

## B. Primes de risque & anomalies (le socle des edges)

### Equity / term / credit / liquidity premia
- **Déf** : rémunération d'un risque non désiré (actions vs cash ; long vs court ; corporate
  vs souverain ; illiquide vs liquide ; Amihud 2002).
- **Pourquoi** : edges *structurels*, capacitaires, explicables — le socle le plus solide.
- **Données** : excès de rendement long terme ; spreads de crédit ; pente de courbe.
- **Erreur** : confondre prime (rémunérée) et alpha (gratuit).

### Factor premia : Value, Momentum, Quality, Size, Low-vol
- **Déf** : Fama-French 3 (1993) puis 5 facteurs (2015 : +profitabilité RMW, +investissement
  CMA) ; momentum (Jegadeesh-Titman 1993, Carhart 1997) ; quality (QMJ, Asness-Frazzini-
  Pedersen 2019) ; low-vol / Betting-Against-Beta (Frazzini-Pedersen 2014).
- **Pourquoi** : anomalies les plus documentées, robustes multi-décennies/multi-marchés.
- **Données** : tri cross-sectionnel par caractéristique ; rendements long-short.
- **Erreur** : **factor zoo** — 382 facteurs publiés (Harvey-Liu-Zhu 2016) ; la plupart sont
  du bruit (sélection/p-hacking). N'utiliser que les facteurs robustes + correction multiple-testing.

### Carry
- **Déf** : rendement d'un actif si « rien ne bouge » (FX carry, roll commodities, term ;
  Koijen-Moskowitz-Pedersen-Vrugt 2018).
- **Pourquoi** : prime cross-asset universelle.
- **Données** : différentiels de taux, contango/backwardation.
- **Erreur** : profil « ramasser des centimes » — crashes en stress.

### Momentum / Time-series momentum (trend)
- **Déf** : persistance des rendements ; TS-momentum cross-asset (Moskowitz-Ooi-Pedersen
  2012 : le rendement 12m passé prédit positivement le rendement futur sur 58 contrats futures).
- **Pourquoi** : anomalie la plus universelle ; cœur du trend-following.
- **Données** : autocorrélation positive ~jusqu'à 12m, reversal au-delà.
- **Erreur** : régime-dependent, momentum crashes, whipsaw en range.

### Volatility risk premium (VRP)
- **Déf** : l'implied vol dépasse en moyenne la realized (variance risk premium ; Bollerslev-
  Tauchen-Zhou 2009 : le VRP prédit les rendements, surtout au trimestre).
- **Formule** : `VRP ≈ IV² − RV²`.
- **Pourquoi** : l'une des primes les plus robustes ; les acheteurs d'assurance sur-paient.
- **Données** : VIX > realized en moyenne ; skew des puts.
- **Erreur** : short-vol nu = gains réguliers, pertes catastrophiques (queue).

## C. Macro & cycle

### Cycle économique & régimes monétaires
- **Déf** : expansion/ralentissement/récession/reprise ; resserrement/assouplissement BC.
- **Pourquoi** : méta-signal — quel edge/actif marche dépend du régime.
- **Données** : croissance (PMI, emploi), inflation, politique BC, liquidité.
- **Erreur** : timing du cycle (délais longs et variables) ; ETF-proxies bruités (leçon 45C).

### Inflation / désinflation
- **Déf** : variation du niveau des prix ; breakevens = anticipations.
- **Pourquoi** : repricie des classes entières (duration, value/growth, commodities).
- **Données** : CPI/PCE, T5YIE/T10YIE, commodities.
- **Erreur** : confondre niveau et *surprise* (c'est la surprise qui meut les prix).

### Courbe des taux, taux courts/longs, duration, convexité
- **Déf** : rendements par maturité ; sensibilité prix/taux (duration), 2e ordre (convexité).
- **Pourquoi** : discount rate de tout actif ; inversion = signal récession classique.
- **Données** : DGS2/DGS10, pente 10y-2y.
- **Erreur** : l'inversion n'est pas un timing (délai 6-24 mois).

### Crédit / spreads
- **Déf** : surcroît corporate vs souverain (OAS) ; prix du risque de défaut + liquidité.
- **Pourquoi** : **thermomètre de risque** avancé ; HY spreads précèdent l'equity stress.
- **Données** : ICE BofA HY/IG OAS (via FRED).
- **Erreur** : marquage retardé en stress fausse les niveaux.

### Liquidité centrale / dollar
- **Déf** : bilan BC, RRP, TGA → net liquidity ; USD = baromètre risk-on/off global.
- **Pourquoi** : driver macro de la liquidité globale et des conditions financières.
- **Données** : WALCL/RRP/TGA (FRED) ; DXY/DTWEXBGS.
- **Erreur** : relation prix/liquidité instable ; définition de « net liquidity » non standard.

## D. Microstructure & coûts
- **Déf** : formation des prix intraday (spread, impact, order flow).
- **Pourquoi** : tout edge se paie en coûts ; capacité limitée par l'impact.
- **Données** : bid-ask, ADV, profondeur.
- **Erreur** : ignorer coûts/slippage → edge fantôme (leçon legacy : 5→10 bps tue le Sharpe).

> **Fil rouge** : les edges les plus solides sont des **primes de risque** et **anomalies
> documentées**, modulées par le **régime macro**, sur des **instruments liquides** — pas des
> corrélations exotiques sur single-name. Cf [`edge_taxonomy.md`](edge_taxonomy.md).
