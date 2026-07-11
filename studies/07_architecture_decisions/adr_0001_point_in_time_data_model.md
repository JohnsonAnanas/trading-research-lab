# ADR-0001 — Point-in-Time / Bitemporal Data Model

_Statut : ACCEPTED (DRAFT_V1) — 2026-06-08. Contexte : 45C R1 (« absence de point-in-time
généralisé ») est le risque critique n°1. Le legacy n'avait du PIT que sur les prix
(bars<asof) + un forward-fill macro — insuffisant pour fundamentals/estimates/révisions._

## Décision retenue

**Modèle bitemporel append-only.** Chaque fait stocké porte deux axes de temps explicites :

| Champ | Sens | Obligatoire |
|---|---|---|
| `event_time` (= observation_time) | quand le fait s'est produit dans le monde (clôture de la barre, période d'un rapport, transaction insider) | oui |
| `known_at` (= release_time) | quand le fait est devenu **connaissable** publiquement (publication, filing_time, release FRED) | **oui — non négociable** |
| `ingest_time` | quand le lab l'a récupéré | oui |
| `revision_time` | quand cette valeur a été révisée (séries révisables) | si applicable |
| `valid_from` / `valid_to` | fenêtre de validité d'une version (bitemporal range) | pour données révisables |

**Règle de lecture (ASOF) :** toute requête de recherche à l'instant de décision `t`
filtre `known_at <= t` (et, pour les révisables, la version dont `valid_from <= t < valid_to`).
On lit le monde **tel qu'il était connu à t**, jamais tel qu'on le sait aujourd'hui.

**Append-only + vintages :** une révision n'écrase jamais une valeur ; elle ajoute une
nouvelle ligne `(event_time, known_at=revision_time, value=v')`. L'historique des vintages
est préservé (ALFRED-style).

## Pourquoi

- C'est la **condition de validité de toute recherche causale** (principe 45B #4 : no
  lookahead). Sans `known_at`, on entraîne sur du futur sans le savoir.
- Le bitemporel sépare proprement « quand c'est arrivé » de « quand on l'a su » — la seule
  façon de gérer les **révisions** (GDP, estimates) sans tricher.
- Append-only = reproductibilité : un backtest peut être rejoué exactement (mêmes vintages).

## Alternatives rejetées

| Alternative | Pourquoi rejetée |
|---|---|
| **Snapshot « dernière valeur »** (latest-only) | Réécrit les révisions → lookahead garanti sur macro/fundamentals. C'est le piège classique. |
| **Timestamp unique** (`date` seul) | Confond event_time et known_at → on ne peut pas distinguer « clôturé le 31/03 » de « publié le 30/04 ». |
| **PIT prix uniquement** (legacy) | Suffit pour OHLCV, insuffisant pour toute donnée révisable ou à délai de publication. |
| **Vintages externes ad hoc** (re-fetch ALFRED à chaque besoin) | Non reproductible, coûteux, fragile. On internalise les vintages. |

## Exemples concrets

- **Annonce earnings** : `event_time` = fin de trimestre (période) ; `known_at` = date/heure
  de publication du communiqué (souvent T+30 à T+45). Une stratégie ne « voit » l'EPS qu'à
  `known_at`, jamais à la fin du trimestre.
- **Série FRED révisée (GDP)** : la valeur du Q1 publiée le 30/04 (`known_at=30/04`,
  `value=2.1`) puis révisée le 30/05 (`known_at=30/05`, `value=1.8`) → **deux lignes**. Un
  backtest au 10/05 lit `2.1` (la seule version alors connue), pas `1.8`. ALFRED vintages.
- **Form 4 (insider)** : `event_time` = date de la transaction ; `known_at` = `filing_time`
  (T+2 jours). Le legacy faisait déjà ça correctement (à conserver).
- **Bougie daily** : `event_time` = date de clôture ; `known_at` = clôture + délai de
  disponibilité (le legacy appliquait un cutoff de 16 min). Pas de révision normalement,
  sauf corrections de corporate actions (alors traitées comme une nouvelle version).

## Comment éviter le lookahead, par source

| Source | Risque principal | Mécanisme PIT |
|---|---|---|
| **OHLCV** | barre du jour vue trop tôt ; ajustements rétroactifs | `known_at` = clôture+délai ; ajustements = nouvelle version (cf corporate actions) |
| **Corporate actions** | dividende/split appliqué avant son annonce | stocker `announce_date` (known_at) ≠ `ex_date` (event_time) ; total-return reconstruit en respectant known_at |
| **FRED/ALFRED macro** | révisions (GDP, emploi) | vintages ALFRED : une ligne par (série, period, known_at) |
| **Earnings / fundamentals** | EPS connu à la fin du trimestre au lieu du communiqué | `known_at` = filing/communiqué ; restatements = nouvelle version |
| **News** | timestamp imprécis, antidaté | `known_at` = horodatage de publication source, jamais event narratif |
| **SEC filings / Form 4 / 13F** | transaction date utilisée au lieu du filing | `known_at` = filing_time ; 13F = T+45j respecté |
| **Options chains** | snapshot horodaté mal | `known_at` = heure du snapshot ; greeks recalculés avec données ≤ known_at |
| **ETF flows** | flux estimés publiés en différé | `known_at` = date de disponibilité de l'estimation, pas la date du flux |

## Règle finale (non négociable)

> **Aucune feature n'existe sans `known_at`.** Une feature dont on ne peut pas dater la
> connaissance est **interdite en recherche causale** (cf [`../05_experiment_backlog/`](../05_experiment_backlog/)
> et les anti-règles de [`../../reports/step45D_architecture_foundation_summary.md`](../../reports/step45D_architecture_foundation_summary.md)).
> Détails de tous les pièges : [`time_semantics_and_lookahead.md`](time_semantics_and_lookahead.md).
