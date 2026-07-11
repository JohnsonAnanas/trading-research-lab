# Data Universe Master Map

_DRAFT_V1 — 2026-06-08. Carte complète des données. Par famille : **utilité · coût ·
disponibilité · point-in-time · risque de biais · priorité**. Approfondit la data map 45B et
la décision provider 46A. Détail sources : [`data_source_research.md`](data_source_research.md)._

| Famille | Utilité | Coût | Disponibilité | Point-in-time | Risque de biais | Priorité |
|---|---|---|---|---|---|---|
| **Prix (OHLCV raw)** | Fondation : returns, vol, momentum, benchmarks | gratuit-faible | élevée | bon (clôture+délai) | survivorship si univers ≠ PIT | **P1** |
| **Corporate actions** | Total-return PIT correct | faible-moyen | moyenne | announce≠ex | annonces manquées | **P1** |
| **Volume / liquidité** | Capacité, ADV, microstructure | gratuit | élevée | bon | feed partiel (IEX) | **P1** |
| **Macro (FRED) latest** | Contexte régime | gratuit | élevée | **non** (révisé) | révisions | P2 |
| **Macro vintages (ALFRED)** | Régime **PIT** robuste | gratuit | bonne | **oui** | couverture variable | **P1** |
| **Rates / yield curve** | Discount rate, récession | gratuit | élevée | bon | conventions | **P1** |
| **Credit spreads (OAS)** | Thermomètre risque avancé | gratuit | bonne | bon | marquage retardé | **P2** |
| **Volatilité / VIX term** | VRP, régime vol | gratuit-moyen | bonne | bon | surfaces payantes | **P2** |
| **ETF flows** | Positioning, flux forcés | faible-moyen | moyenne | T+1 | estimation | P2 |
| **Options chains / IV surface** | Positioning, skew, gamma, VRP | moyen-élevé | moyenne | snapshot | strikes stale, modèle | P2 |
| **Fundamentals PIT** | Value/quality | gratuit-élevé | moyenne | **dur** (restatements) | look-ahead si non PIT | P3 |
| **Earnings estimates / révisions** | Facteur révisions, PEAD | moyen-élevé | moyenne | délicat | survivorship estimés | P2-P3 |
| **SEC filings (10-K/Q)** | Fondamentaux, événementiel | gratuit (EDGAR) | bonne | filing_time | parsing, lag | P3 |
| **Insider / Form 4** | Conviction insider (faible) | gratuit | bonne | T+2 | bruit 10b5-1 | P4 |
| **13F** | Positioning institutionnel | gratuit | bonne | **T+45j** | périmé, longs only | P4 |
| **Short interest / borrow** | Positioning baissier, squeeze | gratuit-élevé | bi-mensuel/daily | lag | lag bi-mensuel | P3 |
| **News / NLP** | Narratives, événements | gratuit-très élevé | élevée | timestamp | source/timestamp bias | P3-P4 |
| **Sentiment** | Extrêmes contrariens | gratuit-élevé | moyenne | T+0-1 | très bruité, gameable | P4 |
| **Alternative data** | Edges uniques | très élevé | faible | variable | panel/historique court | P4 |

## Lecture

- **9 des 10 P1-P2 sont gratuites ou peu chères** (FRED/ALFRED domine, OHLCV gratuit) → un
  socle data sérieux se bâtit à coût quasi nul.
- La **distinction FRED latest vs ALFRED vintages** est critique : FRED latest est *non PIT*
  (révisé) → usage contexte seulement ; ALFRED vintages est *PIT* → recherche causale.
- **Single-name 13F/Form 4** restent **P4** (réfutés en legacy comme signal primaire ;
  13F périmé T+45).
- L'**IV surface / options** est haute valeur (VRP, gamma) mais exigeante (coût, modèle) → P2,
  pas en tout premier.

## Règle d'entrée (rappel ADR-0001)

Toute donnée entre dans le lab avec un **`known_at`** ou n'entre pas. Toute donnée révisable
est **vintage-aware** (ALFRED) ou **interdite** en recherche causale.
