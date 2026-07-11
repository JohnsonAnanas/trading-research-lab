# Asset Classes & Opportunity Families Map

_DRAFT_V1 — 2026-06-08. Carte de haut niveau : où, dans le paysage des actifs et des
familles d'opportunités, un edge peut vivre. Volontairement large pour ne pas
sur-restreindre l'exploration future. Priorité indicative pour un lab qui démarre
(P1 = explorer tôt, P3 = plus tard)._

## A. Classes d'actifs

### Actions (equities) — single name & indices
- **Pourquoi ça compte** : profondeur de données, factor premia documentés (value,
  momentum, quality, size, low-vol), univers énorme.
- **Opportunités** : cross-sectional ranking, earnings revisions, événementiel.
- **Piège legacy** : single-name long-only daily US = très dur (Form 4 tué Phase 13/14,
  mom_60_top régime-dependent). Capacité élevée mais edge structurel rare. **P3 en
  single-name, P2 via ETF/factor.**

### ETF & indices
- **Pourquoi** : liquidité, coûts bas, expression propre d'une vue macro/sectorielle/factor.
- **Opportunités** : allocation tactique, rotation sectorielle, vol-targeting, hedging.
- **Piège legacy** : facile de redécouvrir du bêta (B_qqq_or_gld = QQQ + hedge or). Un
  edge ETF doit battre le buy-and-hold **risk-adjusted ET net de coûts**, pas juste en
  absolu en bull. **P1 comme terrain d'apprentissage propre, P2 comme source d'edge.**

### Taux & crédit (rates / credit)
- **Pourquoi** : pilotent les discount rates et le régime de marché ; courbe des taux et
  spreads de crédit sont des signaux macro avancés (récession, stress).
- **Opportunités** : duration timing, curve trades, credit risk-on/off, carry.
- **P1 comme contexte/régime** (même si on ne trade pas les obligations directement,
  elles informent tout le reste).

### Devises (FX)
- **Pourquoi** : carry, momentum et value FX sont des primes documentées ; marché très
  liquide, macro-driven.
- **Opportunités** : carry baskets, trend, mean-reversion sur paires, risk-on/off proxy.
- **P3** (utile comme signal cross-asset avant comme terrain de trade).

### Matières premières (commodities)
- **Pourquoi** : exposition à l'inflation, term structure (contango/backwardation = carry
  roll yield), diversification.
- **Opportunités** : trend, carry (roll), inventaires, saisonnalité.
- **P3** (l'or a déjà servi de hedge dans le legacy ; à comprendre, pas à sur-pondérer).

### Volatilité & options
- **Pourquoi** : la **volatility risk premium** (implied > realized en moyenne) est l'une
  des primes les plus documentées ; skew, term structure et gamma révèlent le positioning.
- **Opportunités** : vente de vol couverte, dispersion, hedging tail, signaux de
  positioning (gamma, skew).
- **P2** (haute valeur, mais données et risques de queue exigeants).

### Crypto (optionnel, hors scope initial)
- **Pourquoi** : 24/7, données on-chain uniques, jeune et inefficient mais bruité et
  risqué réglementairement.
- **P4** (explicitement déprioritisé au démarrage).

## B. Familles d'opportunités (orthogonales aux classes d'actifs)

Une opportunité = un *type de raison* pour laquelle un prix peut être mal évalué.

### B1. Primes de risque (risk premia)
Rémunération d'un risque que d'autres ne veulent pas porter : equity premium, term
premium, credit premium, **volatility risk premium**, carry, value. **Pourquoi ça
compte** : structurel, capacitaire, explicable. Le socle le plus solide. **P1.**

### B2. Momentum / trend
Persistance des tendances (time-series & cross-sectional). Documenté sur toutes les
classes d'actifs (Moskowitz et al. 2012). **Piège** : régime-dependent, crash de
momentum. **P1-P2.**

### B3. Mean reversion / value
Retour vers une moyenne ou une valeur fondamentale. **Piège** : value trap, timing.
**P2.**

### B4. Macro / liquidity / regime
Le régime macro (croissance, inflation, liquidité banques centrales, crédit) conditionne
quelles autres familles marchent. **Pourquoi** : méta-signal qui module tout le reste.
**P1.**

### B5. Flows & positioning
Flux ETF, positioning options (gamma/dealer), CFTC COT, short interest. **Pourquoi** :
les flux forcés (rebalancing, marges, hedging) créent des mouvements prévisibles à court
terme. **P2.**

### B6. Événementiel (event-driven)
Earnings, M&A, index inclusions, dividendes, spin-offs. **Pourquoi** : événements datés
avec réaction comportementale (drift post-earnings). **P2-P3.**

### B7. Sentiment / narrative
Texte, news, attention. **Pourquoi** : la perception déplace les prix avant les
fondamentaux (reflexivity). **Piège** : très bruité, NLP coûteux. **P3-P4.**

### B8. Microstructure
Liquidité intraday, impact, spread, order flow. **Pourquoi** : edges réels mais
capacité faible et infra exigeante. **P4 au démarrage** (hors portée infra actuelle).

## Lecture transversale

Le lab cherchera d'abord les edges **structurels et explicables** (B1, B4) et les
**signaux modulateurs** (B5) sur des **instruments liquides** (ETF, indices, vol), parce
que c'est là que le ratio (robustesse / fragilité) est le meilleur et que le legacy a
montré que le single-name long-only est un piège. Voir
[`../05_experiment_backlog/research_axes_backlog.md`](../05_experiment_backlog/research_axes_backlog.md).
