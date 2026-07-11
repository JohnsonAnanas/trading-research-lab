# Market Regime Feature Requirements

_Step 48. Cahier des charges **données** du futur Market Regime Monitor : quels familles de
features, quels indicateurs de transition, quelles sources et quelle fraîcheur sont nécessaires
par régime. Dérivé de
[`../../studies/09_master_research_blueprint/market_regime_framework.md`](../../studies/09_master_research_blueprint/market_regime_framework.md)
(12 régimes). **Aucun calcul, aucune donnée réelle, aucune interprétation du marché courant.**_

La matrice machine-lisible est dans
[`../../reports/step48_market_regime_feature_matrix.csv`](../../reports/step48_market_regime_feature_matrix.csv)
(colonnes : `regime, feature_family, feature_id, signal_role, expected_direction, source_dataset,
frequency, pit_requirement, false_signal_risk, priority, notes`). Ce document l'explique.

## Signaux précurseurs prioritaires (blueprint)

Le framework désigne 5 précurseurs centraux pour **détecter les transitions** (le plus dur) :
**HY OAS** (crédit), **courbe 10y-2y** (récession), **VIX term structure** (vol), **net
liquidity WALCL-RRP-TGA** (liquidité), **breadth** (largeur). Ils structurent les exigences
ci-dessous.

## Par régime

### Growth risk-on
- **Familles requises** : `price_trend`, `leadership`, `risk_appetite` (+ `volatility`, `credit` en filtre).
- **Indicateurs de transition** : leadership growth→value qui faiblit, VIX qui monte, HY OAS qui s'élargit.
- **Sources** : prix Stooq/Tiingo (SPY/QQQ), CBOE VIX, ALFRED HY OAS.
- **Risque de faux signal** : faible-moyen (leadership est *lagging* aux inflexions — leçon legacy).
- **Fraîcheur** : prix J+1 ; crédit vintage J+2.

### Broadening / cyclical
- **Familles** : `breadth`, `leadership`.
- **Transition** : RSP/SPY qui monte (broadening), dispersion sectorielle qui s'élargit.
- **Sources** : prix RSP/SPY, panel ETF sectoriels (feature `sector_dispersion_63d` **proposed**, hors MVP).
- **Risque** : élevé (rotation bruitée, leadership ment).
- **Fraîcheur** : prix J+1.

### Inflation / commodity
- **Familles** : `inflation`, `rates` (+ confirmation commodity via prix).
- **Transition** : breakevens 5y en hausse, commodities en hausse, taux nominaux qui montent.
- **Sources** : FRED T5YIE, FRED DGS10, prix DBC.
- **Risque** : moyen (primes de liquidité dans les breakevens ; choc d'offre vs demande).
- **Fraîcheur** : J+1.

### Rates stress
- **Familles** : `rates` (+ `volatility`).
- **Transition** : DGS10 en hausse rapide, courbe qui s'aplatit, vol equity qui monte.
- **Sources** : FRED DGS10/DGS2, CBOE VIX.
- **Risque** : moyen (duration equity sous-estimée — 2022).
- **Fraîcheur** : J+1.

### Credit stress
- **Familles** : `credit`, `volatility`, `liquidity`.
- **Transition** : **HY OAS 20d en hausse** (précurseur clé), IG OAS qui suit, NFCI qui se resserre, VIX qui monte.
- **Sources** : ALFRED HY/IG OAS, ALFRED NFCI, CBOE VIX.
- **Risque** : moyen-élevé (marquage du crédit retardé).
- **Fraîcheur** : crédit vintage J+2 ; NFCI hebdo J+7.

### Liquidity stress
- **Familles** : `liquidity`, `rates`, `credit`.
- **Transition** : net liquidity qui draine (niveau + impulsion 4w), SOFR qui monte, crédit qui co-bouge.
- **Sources** : ALFRED WALCL/RRP/TGA, FRED SOFR, ALFRED HY OAS.
- **Risque** : élevé (corrélations → 1, la diversification meurt).
- **Fraîcheur** : composants hebdo + lag de publication (≤ 8 jours).

### Volatility shock
- **Familles** : `volatility` (+ `risk_appetite`).
- **Transition** : spike VIX, **term structure inversée (backwardation)**, flight-to-safety (SHY/SPY).
- **Sources** : CBOE VIX + VIX3M, prix SHY/SPY.
- **Risque** : élevé (vendre la vol au pire moment ; V-shape mal capté par le trend).
- **Fraîcheur** : J+1 (accès au term structure variable — manuel vs API).

### Recession
- **Familles** : `rates` (courbe), `credit`, `price_trend`, `risk_appetite`.
- **Transition** : inversion de courbe (avance 6-24m), HY OAS élevé, SPY sous SMA200, défensifs qui mènent.
- **Sources** : FRED courbe, ALFRED HY OAS, prix SPY/SHY.
- **Risque** : élevé sur le **timing** (délais longs et variables).
- **Fraîcheur** : J+1 / vintage J+2.

### Recovery
- **Familles** : `rates` (bull steepening), `credit`, `breadth`, `price_trend`.
- **Transition** : pentification de courbe, HY OAS en baisse, breadth qui rebondit, prix qui récupère.
- **Sources** : FRED courbe, ALFRED HY OAS, prix RSP/SPY.
- **Risque** : moyen (faux départs, rallyes de bear market).
- **Fraîcheur** : J+1 / vintage J+2.

### Cross-régime — qualité de données
- **Famille** : `data_quality` (`source_freshness_lag_days`, `missing_feature_count`).
- **Rôle** : **garde-fou de confiance** — une donnée stale ou des inputs manquants doivent
  *bloquer ou dégrader* la classification, jamais produire un faux régime silencieux.

## Régimes non détaillés en v0

`sideways/choppy`, `bubble/euphoria`, `deleveraging` sont dans le framework mais demandent des
features supplémentaires (auto-corrélation, concentration/valorisations, flux/levier — familles
`positioning`/`macro_growth` non peuplées). Ils sont **différés** ; cf `not_implemented_yet` du
JSON.

## Exigence PIT transversale

Toute série révisable (HY/IG OAS, WALCL/RRP/TGA, NFCI) **doit** être sourcée en **vintages
ALFRED** (`known_at = release time`), jamais en FRED latest, sous peine de lookahead. Les
définitions concernées portent `revision_sensitive=True` + `vintage_note`.
