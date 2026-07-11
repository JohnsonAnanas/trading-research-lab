# P1 Data Foundation Spec

_DRAFT_V1 — 2026-06-08. Le socle de données prioritaire (P1) du lab : ce qu'on ingère en
premier, avec contrats, fréquence, fraîcheur, biais et `known_at`. S'appuie sur
[`../02_data_map/data_source_map.md`](../02_data_map/data_source_map.md) (priorisation 45B)
et l'ADR temporel. La matrice triable : [`p1_data_source_decision_matrix.csv`](p1_data_source_decision_matrix.csv)._

## Principe de sélection

On commence par les données **fiables, profondes, peu biaisées, gratuites ou peu chères, et
dont on peut établir le `known_at`**. 9 des 10 prioritaires de 45B sont gratuites (FRED
domine) → on peut bâtir une base sérieuse à coût quasi nul. **Aucune donnée n'entre sans
`known_at`** (ADR-0001).

## Datasets P1 (par rôle)

### 1. OHLCV — ajusté (total-return) ET non ajusté (raw)
- **Rôle** : fondation de tout (returns, vol, momentum, benchmarks).
- **Contrat** : par `instrument_id` : `(date, open, high, low, close, volume)` brut + une vue
  ajustée reconstruite à partir des corporate actions (pas un champ « adjusted » opaque).
- **Fréquence / fraîcheur** : daily / EOD (T+0 après clôture + délai).
- **known_at** : clôture + délai de disponibilité provider.
- **Biais** : **survivorship** (sources gratuites = survivants) ; erreurs d'ajustement.
- **Contrainte** : stocker le **raw** + reconstruire l'ajusté PIT-correctement (cf #3).

### 2. Corporate actions (splits, dividendes, spin-offs)
- **Rôle** : reconstruire un total-return correct et PIT-aware.
- **Contrat** : `(instrument_id, type, ex_date=event_time, announce_date=known_at, ratio/amount)`.
- **Fréquence / fraîcheur** : événementiel / EOD.
- **known_at** : `announce_date` (≠ `ex_date`).
- **Biais** : annonces manquées, dates approximatives.
- **Contrainte** : ne jamais appliquer un ajustement avant son `announce_date`.

### 3. FRED / ALFRED macro vintages
- **Rôle** : régime macro (croissance, inflation, emploi, liquidité) — le méta-signal qui
  module tout (leçon 45B/45C).
- **Contrat** : `release(series_id, period=event_time, known_at, value, revision_time)` — une
  ligne par vintage.
- **Fréquence / fraîcheur** : mensuel/hebdo / délai de publication par série.
- **known_at** : date de release ALFRED.
- **Biais** : **révisions** (le cas d'école de l'ADR-0001).
- **Contrainte** : vintages obligatoires (ALFRED), pas le « latest ».

### 4. Rates / yield curve
- **Rôle** : discount rates, régime, signal récession (inversion).
- **Contrat** : `(series_id, date, value)` par maturité (DGS2, DGS10…).
- **Fréquence / fraîcheur** : daily / T+1.
- **known_at** : date de publication FRED.
- **Biais** : faible (conventions CMT vs zéro-coupon à noter).

### 5. Credit spreads (ICE BofA OAS)
- **Rôle** : thermomètre de risque, signal avancé de stress equity.
- **Contrat** : `(series_id, date, value)` (HY, IG).
- **Fréquence / fraîcheur** : daily / T+1.
- **known_at** : publication FRED.
- **Biais** : marquage retardé en stress.

### 6. Volatility / VIX (term structure)
- **Rôle** : VRP, régime de vol, positioning.
- **Contrat** : `(series_id, date, value)` (VIX, VIX9D/3M, VVIX, SKEW).
- **Fréquence / fraîcheur** : daily / T+0.
- **known_at** : clôture CBOE.
- **Biais** : faible (indices exchange).

### 7. ETF universe / liquidity
- **Rôle** : définir l'univers tradable liquide + mesures de liquidité (ADV).
- **Contrat** : liste curated d'ETF (instrument_id) + ADV dérivé des barres + AUM si dispo.
- **Fréquence / fraîcheur** : daily (ADV) / EOD.
- **known_at** : EOD ; appartenance à l'univers = PIT (valid_from/valid_to).
- **Biais** : **survivorship** (ETF fermés) ; appartenance d'univers rétroactive.
- **Contrainte** : commencer par une liste fixe d'ETF ultra-liquides, étendre prudemment.

### 8. Sector / factor ETFs (OHLCV)
- **Rôle** : breadth, leadership sectoriel, factor premia via ETF.
- **Contrat** : OHLCV (comme #1) pour XLK/XLE/…/MTUM/QUAL/VLUE/…
- **Fréquence / fraîcheur** : daily / EOD.
- **known_at** : EOD.
- **Biais** : survivorship (factor ETFs récents), historique limité.

### 9. (Référentiel) Trading calendar / exchange
- **Rôle** : infrastructure — alignement temporel, jours ouvrés, fériés.
- **Contrat** : `calendar(sessions, holidays)`, `exchange(mic, timezone)`.
- **Fréquence / fraîcheur** : statique/annuel.
- **known_at** : connu à l'avance (calendrier publié).
- **Biais** : faible.
- **Contrainte** : tout horodatage en UTC + lag de publication par série.

## Minimum Viable Data Lake (cible 45E)

Le plus petit lake qui permet une première recherche honnête :

```
raw/
  ohlcv/<provider>/<instrument>/ingest_date=.../part.parquet      (raw bars)
  corporate_actions/<provider>/...
  fred/<series_id>/ingest_date=.../part.parquet                   (vintages ALFRED)
staged/
  ohlcv/, corporate_actions/, macro/                              (normalisé, known_at conservé)
curated/
  prices_total_return/asof=.../...                                (ajusté PIT-correct)
  macro_pit/asof=.../...
reference/
  instruments, listings, issuers, exchanges, calendars           (référentiel)
catalog.duckdb                                                    (vues + ASOF)
registry.sqlite                                                   (expériences — ADR-0003)
```

**Critère de « socle prêt »** : on peut, pour un `t` donné, produire un panneau de prix
total-return PIT-correct + les séries macro telles que connues à `t`, avec lineage complet.
À ce moment seulement, le premier backtest harness a du sens (cf [`first_build_backlog.md`](first_build_backlog.md)).

## Ce qu'on N'ingère PAS en P1
Options chains, earnings/estimates, news, Form 4/13F, alt data (P3-P4 de 45B) — exigeants
(coût, NLP, PIT difficile) et hors socle. On les ajoute seulement quand le socle + le moteur
sont solides.
