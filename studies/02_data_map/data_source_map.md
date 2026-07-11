# Data Source Map

_DRAFT_V1 — 2026-06-08. Carte des familles de données. Pour chaque famille : utilité,
fréquence, délai, coût probable, source possible, biais, difficulté d'intégration,
priorité. Priorité P1 (intégrer tôt) → P4 (plus tard / optionnel). La version triable
est dans [`data_priority_matrix.csv`](data_priority_matrix.csv)._

> **Principe directeur de la carte** : un lab data-driven se construit autour des données
> **fiables, profondes, peu biaisées et bon marché** d'abord (prix, macro, taux), puis
> ajoute les couches à plus fort edge mais plus exigeantes (vol, options, flux). On
> n'intègre une source que si on sait la rendre **point-in-time** (cf
> [`../03_research_protocol/backtest_standards.md`](../03_research_protocol/backtest_standards.md)).

---

## P1 — Socle (intégrer en premier)

### OHLCV prices
- **Utilité** : fondation de tout (returns, vol, momentum, benchmarks). Rien ne se fait sans.
- **Fréquence / délai** : daily (ou intraday) / temps quasi réel à T+0.
- **Coût** : gratuit → faible.
- **Sources** : Alpaca (déjà utilisé par le legacy), Stooq, Yahoo, Tiingo, Polygon ;
  Norgate/CRSP pour un univers **survivorship-free**.
- **Biais** : survivorship si l'univers n'inclut pas les delistings ; erreurs
  d'ajustement splits/dividendes ; total-return vs price-return.
- **Difficulté** : faible (mais l'ajustement propre et l'univers point-in-time sont le
  vrai travail).
- **Priorité : P1.**

### Macro / FRED
- **Utilité** : régime macro (croissance, inflation, emploi, liquidité). Méta-signal qui
  module quelles familles d'edge marchent (leçon legacy : le régime domine).
- **Fréquence / délai** : mensuel/hebdo / délai de publication + **révisions**.
- **Coût** : **gratuit** (FRED est la référence).
- **Sources** : FRED / ALFRED (vintages point-in-time), BLS, BEA.
- **Biais** : **révisions** (le GDP publié ≠ GDP final) → exiger ALFRED pour le
  point-in-time ; release lag.
- **Difficulté** : faible-moyenne (le point-in-time via vintages est le piège).
- **Priorité : P1.**

### Rates / yield curve
- **Utilité** : discount rates, régime, signal récession (inversion), contexte risk-on/off.
- **Fréquence / délai** : daily / T+0-1.
- **Coût** : gratuit.
- **Sources** : FRED (DGS2, DGS10…), US Treasury.
- **Biais** : faible (données propres) ; attention aux conventions (CMT vs zero-coupon).
- **Difficulté** : faible.
- **Priorité : P1.**

---

## P2 — Couches à fort edge (intégrer ensuite)

### Credit spreads
- **Utilité** : thermomètre du risque ; HY spreads = signal avancé de stress equity.
- **Fréquence / délai** : daily / T+0-1.
- **Coût** : gratuit.
- **Sources** : FRED (ICE BofA OAS : BAMLH0A0HYM2, BAMLC0A0CM…).
- **Biais** : marquage retardé en stress, illiquidité fausse les niveaux.
- **Difficulté** : faible.
- **Priorité : P2.**

### Volatility data
- **Utilité** : VRP, régime de vol, signal de stress/positioning (VIX term structure, SKEW).
- **Fréquence / délai** : daily/intraday / T+0.
- **Coût** : gratuit (indices CBOE) → moyen (surfaces).
- **Sources** : CBOE (VIX, VIX9D/3M/6M, VVIX, SKEW, put/call), yfinance pour les indices.
- **Biais** : faible sur les indices ; les surfaces complètes coûtent.
- **Difficulté** : faible (indices) → moyenne (term structure complète).
- **Priorité : P2.**

### ETF flows
- **Utilité** : positioning et flux forcés ; rotations sectorielles/factor.
- **Fréquence / délai** : daily / T+1.
- **Coût** : faible-moyen.
- **Sources** : données issuers, ETF.com, ou estimation via Δ(AUM) ajusté du rendement.
- **Biais** : estimation bruitée, AP arbitrage, délai.
- **Difficulté** : moyenne.
- **Priorité : P2.**

### Earnings estimates / revisions
- **Utilité** : la **révision** d'estimations est un facteur documenté (drift) ; meilleure
  que le niveau brut.
- **Fréquence / délai** : événementiel + continu / variable.
- **Coût** : moyen-élevé (IBES cher) ; alternatives moins chères existent.
- **Sources** : Zacks, FMP, Tiingo, Estimize ; IBES/Refinitiv (cher).
- **Biais** : survivorship dans les estimés, sélection, herding analystes.
- **Difficulté** : moyenne-élevée (point-in-time des estimés est délicat).
- **Priorité : P2.**

### Options chains
- **Utilité** : positioning (gamma, skew), expression VRP, signaux dealer.
- **Fréquence / délai** : intraday/EOD / T+0.
- **Coût** : moyen-élevé (OPRA complet cher).
- **Sources** : ORATS, CBOE DataShop, Polygon, Tradier.
- **Biais** : timing du snapshot, strikes illiquides stale, modèle de greeks.
- **Difficulté** : élevée (volume de données, IV surface, nettoyage).
- **Priorité : P2** (haute valeur mais exigeant — pas en tout premier).

### Central bank / net liquidity
- **Utilité** : driver macro de la liquidité globale (Fed balance sheet, RRP, TGA).
- **Fréquence / délai** : hebdomadaire / T+quelques jours.
- **Coût** : gratuit.
- **Sources** : FRED (WALCL, RRPONTSYD, WTREGEN → net liquidity calculable).
- **Biais** : définition de « net liquidity » non standardisée ; relation au marché instable.
- **Difficulté** : faible-moyenne.
- **Priorité : P2.**

---

## P3 — Contexte / complément (plus tard, ou en signal secondaire)

### Fundamentals
- **Utilité** : value/quality factors, filtres de solidité.
- **Fréquence / délai** : trimestriel / reporting lag (semaines).
- **Coût** : gratuit (EDGAR XBRL) → élevé (Compustat).
- **Sources** : SEC EDGAR (XBRL), Sharadar SF1 (point-in-time), FMP.
- **Biais** : **restatements**, look-ahead si non point-in-time, reporting lag.
- **Difficulté** : élevée (le point-in-time fondamental est un projet en soi).
- **Priorité : P3.**

### SEC filings / Form 4 / 13F
- **Utilité** : positioning insiders/institutionnels (contexte, pas timing).
- **Fréquence / délai** : événementiel / **13F : T+45 jours** ; Form 4 : T+2 jours.
- **Coût** : gratuit (EDGAR).
- **Sources** : SEC EDGAR ; **adapters déjà écrits dans le legacy** (à auditer en 45C).
- **Biais** : 13F = longs US only, T+45 périmé ; Form 4 = bruit 10b5-1, M (exercices) faibles.
- **Difficulté** : moyenne (parsing) — déjà fait côté legacy.
- **Priorité : P3** (⚠️ leçon legacy : **faible en signal primaire single-name**).

### Short interest
- **Utilité** : positioning baissier, carburant de squeeze.
- **Fréquence / délai** : FINRA **bi-mensuel** (gratuit) ou estimés quotidiens (payant).
- **Coût** : gratuit (FINRA) → élevé (Ortex/S3 daily).
- **Sources** : FINRA, Nasdaq ; Ortex/S3 pour le daily.
- **Biais** : lag bi-mensuel énorme ; estimés payants bruités.
- **Difficulté** : faible.
- **Priorité : P3.**

### Institutional ownership
- **Utilité** : concentration, accumulation/distribution institutionnelle.
- **Fréquence / délai** : trimestriel / T+45 (via 13F).
- **Coût** : gratuit-moyen.
- **Sources** : 13F agrégé, WhaleWisdom.
- **Biais** : recouvre 13F (mêmes limites), périmé.
- **Difficulté** : moyenne.
- **Priorité : P3.**

### Insider transactions
- **Utilité** : achats open-market C-suite = signal de conviction (faible mais réel).
- **Fréquence / délai** : Form 4 T+2 jours.
- **Coût** : gratuit.
- **Sources** : SEC EDGAR, OpenInsider.
- **Biais** : recouvre Form 4 ; plans 10b5-1 programmés = faux signal.
- **Difficulté** : faible-moyenne.
- **Priorité : P3.**

### Analyst ratings
- **Utilité** : sentiment sell-side, changements de reco (drift).
- **Fréquence / délai** : événementiel / T+0-1.
- **Coût** : faible-moyen.
- **Sources** : FMP, Benzinga, TipRanks.
- **Biais** : herding, conflits d'intérêt, lag vs prix.
- **Difficulté** : faible.
- **Priorité : P3.**

### News / narratives
- **Utilité** : détection d'événements, narratives émergentes (reflexivity).
- **Fréquence / délai** : temps réel / T+0.
- **Coût** : gratuit (GDELT) → très élevé (RavenPack).
- **Sources** : GDELT, NewsAPI, Benzinga ; RavenPack (cher).
- **Biais** : dédup, timestamp, biais de source, sur-couverture des large-caps.
- **Difficulté** : élevée (NLP, normalisation, point-in-time).
- **Priorité : P3.**

---

## P4 — Optionnel / déprioritisé au démarrage

### Sentiment
- **Utilité** : extrêmes contrariens (AAII, put/call, Fear&Greed, social).
- **Fréquence / délai** : daily-hebdo / T+0-1.
- **Coût** : gratuit (AAII, put/call) → élevé (social premium).
- **Sources** : AAII, CBOE put/call, StockTwits.
- **Biais** : **très bruité**, gameable, faible signal/bruit.
- **Difficulté** : moyenne.
- **Priorité : P4.**

### Alternative data
- **Utilité** : edges uniques (credit card, satellite, web traffic, app downloads).
- **Fréquence / délai** : variable / souvent retardé.
- **Coût** : **très élevé**.
- **Sources** : vendors spécialisés.
- **Biais** : panel bias, **historique court**, capacité faible, vendor risk.
- **Difficulté** : très élevée.
- **Priorité : P4** (pas avant d'avoir un process solide et un budget justifié).

---

## Synthèse — ordre de priorité

| # | Famille | Priorité | Pourquoi en premier / en dernier |
|---|---|---|---|
| 1 | OHLCV prices | P1 | Fondation de tout |
| 2 | Macro / FRED | P1 | Le régime domine (gratuit, profond) |
| 3 | Rates / yield curve | P1 | Discount rates + régime (gratuit) |
| 4 | Credit spreads | P2 | Thermomètre de risque avancé (gratuit) |
| 5 | Volatility data | P2 | VRP + régime de vol |
| 6 | ETF flows | P2 | Positioning / flux forcés |
| 7 | Earnings revisions | P2 | Facteur documenté |
| 8 | Options chains | P2 | Positioning/skew/gamma (exigeant) |
| 9 | Central bank liquidity | P2 | Driver macro de liquidité (gratuit) |
| 10 | Fundamentals | P3 | Value/quality (point-in-time dur) |
| 11 | SEC Form 4 / 13F | P3 | Contexte, pas signal primaire (leçon legacy) |
| 12 | Short interest | P3 | Squeeze fuel (lag bi-mensuel) |
| 13 | Institutional ownership | P3 | Recouvre 13F |
| 14 | Insider transactions | P3 | Recouvre Form 4 |
| 15 | Analyst ratings | P3 | Sentiment sell-side |
| 16 | News / narratives | P3 | NLP lourd |
| 17 | Sentiment | P4 | Très bruité |
| 18 | Alternative data | P4 | Cher, capacité faible |

**Lecture** : 9 des 10 sources prioritaires (P1-P2) sont **gratuites ou peu chères et
peu biaisées** (FRED domine). Le lab peut démarrer une base de données sérieuse à coût
quasi nul, et réserver le budget aux couches exigeantes (options, estimates) une fois le
process prouvé.
