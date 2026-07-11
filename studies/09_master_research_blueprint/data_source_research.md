# Data Source Research

_DRAFT_V1 — 2026-06-08. Comparaison concrète des sources (gratuit / peu cher / pro) et
décision « maintenant vs payant ». Consolide la décision provider 46A
([`../08_data_provider_decisions/`](../08_data_provider_decisions/)) et le bootstrap 46D
([`../../docs/data/data_source_bootstrap.md`](../../docs/data/data_source_bootstrap.md))._

## Gratuit (faisable maintenant)

| Donnée | Source | Limite clé |
|---|---|---|
| OHLCV ETF/liquides | **Stooq** (CSV→parquet) | non survivorship-free ; ajustements opaques → reconstruire total-return |
| OHLCV cross-check | Yahoo/yfinance | adjusted opaque non-PIT ; ToS ; cross-check only |
| Macro vintages (PIT) | **ALFRED** | couverture variable par série |
| Macro latest | FRED | révisé (non PIT) → contexte only |
| Taux / courbe | FRED (DGS2/DGS10) | conventions CMT |
| Credit spreads | FRED (ICE BofA OAS) | marquage retardé en stress |
| Volatilité (indices) | CBOE / FRED (VIXCLS) | surfaces complètes payantes |
| SEC filings / Form 4 / 13F | EDGAR | parsing ; 13F T+45j |
| Short interest | FINRA | bi-mensuel (lag) |

## Peu cher (upgrade ciblé)

| Donnée | Source | Apport |
|---|---|---|
| OHLCV + div/splits séparés | **Tiingo** (~$10-30/mo) | total-return reconstructible proprement |
| OHLCV + délisted/actions | EODHD (~$20-60/mo) | survivorship-free-ish, cloud API |
| Options EOD / IV | ORATS / Tradier / Polygon (tiers) | VRP, skew, gamma (commencer indices) |

## Professionnel (différé, justifié par le single-name)

| Donnée | Source | Quand |
|---|---|---|
| Equities survivorship-free + PIT index membership | **Norgate** (~few hundred $/yr) | dès qu'on attaque le single-name sérieux |
| Gold standard (delisting returns, 1925+) | CRSP (WRDS) | si affiliation académique |
| Fundamentals PIT | Sharadar SF1 / Compustat | recherche factorielle fondamentale |
| Estimates/révisions PIT | IBES/Zacks/FMP | facteur révisions |
| Institutionnel | Bloomberg/Refinitiv | référence seulement (coût irréaliste) |

## Décision « maintenant vs payant »

**Maintenant (gratuit)** : socle P1 = OHLCV (Stooq, ETF/liquides, étiqueté non-survivorship-
free) + macro PIT (ALFRED) + taux + crédit + VIX. Suffisant pour les axes **macro/régime,
cross-asset, vol, trend** sur instruments liquides — là où le survivorship est moins critique.

**Payant (différé)** : Norgate/CRSP **uniquement** quand on passe au **single-name
survivorship-free** (cross-section/factor/événementiel) ; options EOD (Tiingo/ORATS) pour le
VRP single-name ; estimates PIT pour le facteur révisions. **Ne pas acheter avant** que le
socle gratuit + le moteur de validation soient prouvés.

## Garde-fous (rappel)

- Jamais Yahoo adjusted comme vérité PIT ; jamais Alpaca comme socle historique (réf
  exécution only).
- Tout dataset entre avec `known_at` + `content_hash` ; enregistré comme `source` +
  `dataset_snapshot` (registre 45F).
- Licences : **ne jamais committer ni redistribuer** les données.
