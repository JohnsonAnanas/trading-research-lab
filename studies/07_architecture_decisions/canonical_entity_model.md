# Canonical Entity Model

_DRAFT_V1 — 2026-06-08. Les entités du domaine du lab et leurs relations. Objectif : un
vocabulaire stable et non ambigu. **Distinction critique : `instrument` ≠ `ticker`/`listing`
≠ `issuer`** — la confusion des trois est une source classique de bugs (survivorship,
réutilisation de tickers, multi-cotation)._

## Les entités

### Données de marché & référentiel

| Entité | Définition | Clés / champs notables |
|---|---|---|
| **instrument** | Le contrat financier abstrait (une action, un ETF, un future, une option). Identité **stable dans le temps**, indépendante du ticker. | `instrument_id` (interne, stable), `type` (equity/etf/future/option/index), `currency` |
| **listing** | Une cotation d'un instrument sur une place, sous un **ticker** donné, sur une période. Un instrument peut avoir plusieurs listings (multi-cotation, changement de ticker). | `listing_id`, `instrument_id`, `ticker`, `exchange_id`, `valid_from`, `valid_to` |
| **issuer** | L'entité émettrice (entreprise, sponsor d'ETF, État). Un issuer émet ≥1 instrument. | `issuer_id`, `name`, `lei`, `cik` (SEC) |
| **exchange** | La place de cotation. | `exchange_id`, `mic`, `name`, `timezone`, `calendar_id` |
| **calendar** | Le calendrier de trading (jours ouvrés, fériés, demi-séances). | `calendar_id`, `sessions[]`, `holidays[]` |
| **corporate_action** | Un événement affectant l'instrument (split, dividende, spin-off, fusion). | `id`, `instrument_id`, `type`, `event_time` (ex_date), `known_at` (announce_date), `ratio/amount` |

> **Pourquoi séparer instrument / ticker (listing) / issuer ?**
> - Un **ticker est réutilisé** : `AAA` peut désigner une société morte puis une autre. Lier
>   les prix à `instrument_id` (stable), pas au ticker, évite le mélange.
> - Un instrument **change de ticker** (rebranding) : le listing capte `valid_from/valid_to`.
> - Le **survivorship** se gère au niveau instrument (inclure les morts), pas ticker.
> - Un issuer émet plusieurs instruments (classes A/B, ETF multiples) : ne pas confondre.

### Données macro & événementielles

| Entité | Définition | Champs notables |
|---|---|---|
| **macro_series** | Une série temporelle macro (FRED/ALFRED : DGS10, WALCL, HY OAS…). | `series_id`, `source`, `frequency`, `unit`, `publication_lag` |
| **release** | Une publication/vintage d'une valeur (gère les révisions). | `id`, `series_id` (ou dataset), `period` (event_time), `known_at`, `value`, `revision_time` |
| **filing** | Un dépôt réglementaire (SEC : 10-Q, Form 4, 13F). | `id`, `issuer_id`/`instrument_id`, `form_type`, `event_time`, `known_at` (filing_time), `accession` |
| **news_event** | Un item de news/narrative horodaté. | `id`, `instrument_id?`, `known_at` (publication), `source`, `payload` |

### Recherche & portefeuille

| Entité | Définition | Champs notables |
|---|---|---|
| **feature** | Une variable dérivée, versionnée, no-lookahead. | `name`, `version`, `definition_hash`, `inputs[]@version`, `known_at` (héritée des inputs) |
| **thesis** | Une idée d'edge + mécanisme. | `id`, `narrative`, `mechanism`, `axis` |
| **experiment** | Une exécution de recherche (cf [`adr_0003_experiment_registry.md`](adr_0003_experiment_registry.md)). | `id`, `hypothesis_id`, `dataset_snapshot_id`, `feature_set_id`, `status` |
| **portfolio** | Un ensemble d'allocations cibles d'une stratégie à une date. | `id`, `strategy_id`, `asof_date`, `weights{instrument_id: w}` |
| **order** | Une intention d'ordre (réservée à `execution_quarantine`). | `id`, `instrument_id`, `side`, `qty/notional`, `status` — **jamais créée par research** |

## Relations (vue d'ensemble)

```
issuer ──< instrument ──< listing >── exchange ── calendar
            │   └──< corporate_action
            └──< filing
macro_series ──< release
instrument ──< news_event
feature (inputs: instrument bars, macro_series, …) ──< experiment(thesis) ──< portfolio ──< order(quarantine)
```

## Règles de modélisation

1. **`instrument_id` est la clé de jointure des prix/features**, jamais le ticker.
2. **Tout fait daté porte `event_time` ET `known_at`** (cf [`adr_0001_point_in_time_data_model.md`](adr_0001_point_in_time_data_model.md)).
3. **`order` n'existe que dans `execution_quarantine`** ; research produit au plus un `portfolio`
   (cibles), jamais d'ordre.
4. **`corporate_action` distingue `announce_date` (known_at) et `ex_date` (event_time)** —
   essentiel pour un total-return PIT-correct.
5. **L'univers est défini au niveau `instrument` avec ses morts** (survivorship-free).
