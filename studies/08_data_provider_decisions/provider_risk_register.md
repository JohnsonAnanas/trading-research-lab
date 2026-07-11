# Provider Risk Register

_DRAFT_V1 — 2026-06-08. Risques par provider + risques transverses + mitigations + décision
stop/go. Complète [`ohlcv_provider_decision.md`](ohlcv_provider_decision.md)._

## Risques par provider (top)

| Provider | Risque principal | Gravité | Mitigation | Stop/Go |
|---|---|---|---|---|
| **Stooq** (MVP primaire) | Survivorship partiel ; ajustements peu documentés | Moyenne | Limiter aux **ETF/indices/liquides** ; étiqueter `survivorship_free=false` ; reconstruire le total-return | **GO (MVP, étiqueté)** |
| **Tiingo** (MVP upgrade) | Survivorship limité ; coût récurrent | Faible-moyenne | Utiliser pour div/splits séparés ; rester sur liquides | **GO (optionnel, peu cher)** |
| **Yahoo/yfinance** | Adjusted opaque non-PIT ; API non officielle ; ToS | Élevée | **Cross-check uniquement**, jamais primaire ni redistribué | **GO cross-check / NO-GO primaire** |
| **Alpaca** | IEX ≈ 2-3 % du volume ; historique peu profond | Élevée (comme historique) | Réserver à l'**exécution paper** (execution_quarantine) | **NO-GO historique / GO exécution future** |
| **Nasdaq Data Link (free)** | WIKI EOD discontinué ; pas d'OHLCV equity gratuit | Élevée | Ne pas compter dessus | **NO-GO** |
| **Norgate** (robuste reco) | App desktop Windows ; coût annuel ; verrou fournisseur | Faible-moyenne | Snapshots hashés + export parquet ; budget annuel modéré | **GO (quand single-name)** |
| **CRSP** | Coût ; licence académique | Élevée (accès) | Seulement si affiliation/WRDS | **CONDITIONNEL (affiliation)** |
| **Polygon** | Coût des tiers profonds ; survivorship non central | Moyenne | Alternative API/intraday ; flat files | **GO alt (si API préférée)** |
| **EODHD** | Qualité variable selon marché ; coût | Moyenne | Alternative cloud survivorship-free-ish | **GO alt cloud** |
| **Bloomberg/Refinitiv** | Coût/licence irréalistes | Élevée | Référence seulement | **NO-GO** |

## Risques transverses

| Risque | Description | Mitigation |
|---|---|---|
| **Survivorship caché** | Source gratuite = survivants → faux edge long-only (leçon 45C). | Univers PIT avec délisted dès qu'on touche le single-name ; étiqueter tout MVP. |
| **Adjusted opaque non-PIT** | « adjusted close » back-adjusté change rétroactivement. | Raw + actions → reconstruction ; sinon `provider_adjusted` + caveat. |
| **Double adjustment** | Ajuster une série déjà ajustée. | Toujours partir du raw immuable. |
| **Verrou fournisseur** | Dépendre d'un seul provider/format. | Couche provider abstraite ; snapshots **hashés** en parquet → portables. |
| **Dérive silencieuse des données** | Le provider corrige l'historique sans prévenir. | `content_hash` par snapshot ; détecter les changements de hash. |
| **Licence / redistribution** | ToS interdisant la redistribution (Yahoo, providers payants). | Pas de redistribution ; usage research perso ; **ne jamais committer les données**. |
| **Profondeur insuffisante** | Fenêtre trop courte (tier Alpaca 2020 — leçon legacy : 1 seul bear). | Choisir un provider avec historique profond pour la validation multi-régimes. |
| **Coût qui dérape** | Empiler des abonnements. | N'acheter le payant que quand le single-name le justifie ; MVP gratuit d'abord. |

## Décision stop/go globale

- **GO immédiat (no-cost)** : socle MVP **Stooq** (ETF/liquides), étiqueté non
  survivorship-free, total-return reconstruit. Optionnel **Tiingo** si on veut div/splits
  séparés proprement.
- **GO différé (paid)** : **Norgate** (ou EODHD/Polygon/CRSP) **dès** qu'on attaque le
  single-name equity sérieux — pas avant.
- **NO-GO primaire** : Yahoo, Alpaca, Nasdaq Data Link free, Bloomberg/Refinitiv.

## Condition bloquante avant tout fetch

Aucun fetch tant que [`step46B_ingestion_readiness_checklist.md`](step46B_ingestion_readiness_checklist.md)
n'est pas satisfait (lake gitignoré, source+snapshot enregistrés au registre, dry-run par
défaut, known_at présent).
