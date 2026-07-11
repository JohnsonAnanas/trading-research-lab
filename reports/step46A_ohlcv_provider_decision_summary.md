# Step 46A — OHLCV Provider Decision Summary

_2026-06-08. Étude de décision (no-code). Aucun fetch, aucune ingestion, aucune DB, aucune
stratégie. 7 documents + 1 CSV + 1 JSON produits._

## Résumé exécutif

Aucun provider ne gagne sur tous les axes : **gratuit & facile** (Stooq, Yahoo, Alpaca) ⟂
**survivorship-free & point-in-time** (Norgate, CRSP). La décision est donc **à deux
horizons**. **MVP** : **Stooq** (primaire, ETF/indices/liquides), **Tiingo** en upgrade peu
cher (dividendes/splits séparés → total-return reconstructible), **Yahoo** en cross-check
seulement — le tout **étiqueté non survivorship-free**. **Robuste** (single-name equity) :
**Norgate Data** recommandé (abordable, survivorship-free, PIT index membership), **CRSP** en
gold standard si affiliation, **EODHD/Polygon** en alternative cloud. Rejetés comme source
historique primaire : **Alpaca** (IEX ≈ 2-3 % du volume, peu profond ; réservé à l'exécution
paper), **Yahoo** (adjusted opaque non-PIT, ToS), **Nasdaq Data Link free** (WIKI discontinué),
**Bloomberg/Refinitiv** (coût irréaliste). Règle structurante : le **total-return se
reconstruit depuis raw + corporate actions** (ou `provider_adjusted` + caveat), jamais une
colonne « adjusted close » opaque. Un provider gratuit suffit pour l'**ETF macro/cross-asset**,
**pas** pour prétendre à une vérité survivorship-free sur **actions individuelles**.

## Provider MVP recommandé
**Stooq** (primaire, CSV→parquet, ETF/indices/liquides) + **Tiingo** (upgrade ~10-30 $/mo,
div/splits séparés). **Yahoo/yfinance = cross-check uniquement** (non-PIT). Tous étiquetés
`survivorship_free = false`.

## Provider robuste recommandé
**Norgate Data** (survivorship-free + PIT index membership + total-return, ~quelques
centaines $/an). **CRSP** si affiliation académique/WRDS. **EODHD** / **Polygon.io** en
alternatives cloud/API.

## Providers rejetés comme primaire (et pourquoi)
- **Alpaca** : feed IEX partiel (~2-3 % du volume), historique peu profond, pas de délisted →
  rôle = **exécution paper** future, pas le socle historique.
- **Yahoo/yfinance** : adjusted close **back-adjusté opaque** (non-PIT, pas de `known_at`),
  survivorship biaisé, API non officielle, **ToS** anti-redistribution → cross-check seulement.
- **Nasdaq Data Link (free)** : **WIKI EOD discontinué (2018)** → pas d'OHLCV equity gratuit viable.
- **Bloomberg/Refinitiv** : coût/licence irréalistes → référence seulement.

## Décision corporate actions / total-return
Stocker **raw OHLCV immuable** + **corporate_action** (splits + dividendes, `announce_date`
≠ `ex_date`) **séparément**. Calculer `daily_total_return` comme **série dérivée versionnée**
(`adjustment_method`, `source_snapshot_id`, `feature_version`). **Ne jamais** traiter un
« adjusted close » provider comme vérité PIT ; si utilisé faute de mieux, tag
`provider_adjusted` + risque documenté. Pièges traités : adjusted opaque, double adjustment,
ex-date vs announce-date, symbol changes, delistings.

## Contrat P1 OHLCV retenu
4 tables (cf [`../studies/08_data_provider_decisions/p1_ohlcv_data_contract.md`](../studies/08_data_provider_decisions/p1_ohlcv_data_contract.md)) :
`instrument_master` (instrument≠ticker≠issuer, délisted inclus), `daily_ohlcv_raw` (immuable,
`event_time`/`known_at`/`ingest_time`/`content_hash`), `corporate_action` (announce/ex/record/
payable, `value`, `adjustment_factor`), `daily_total_return` (dérivé versionné, `source_snapshot_id`).
Jointure par `instrument_id`, `known_at` partout, enregistrement `source`+`dataset_snapshot`
au registre 45F.

## Principaux risques
1. Survivorship caché (source gratuite = survivants → faux edge). 2. Adjusted opaque non-PIT.
3. Double adjustment. 4. Verrou fournisseur. 5. Dérive silencieuse de l'historique (→ hash).
6. Licence/redistribution (ne jamais committer les données). 7. Profondeur insuffisante
(1 seul régime). 8. Coût qui dérape (acheter le payant seulement quand le single-name le justifie).

## Résultat tests / import-boundary
- `python -m unittest discover -s tests` → **20 tests OK** (inchangés).
- `python tools/check_import_boundaries.py src` → **exit 0**.
- `python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad` → **exit 1** (attendu).

## Confirmations
Aucun fetch · aucune ingestion · aucune donnée de marché téléchargée · aucune DB créée ·
aucun backtest · aucune stratégie · aucun broker/Alpaca · aucun scheduler · aucun code
d'ingestion. Uniquement docs/CSV/JSON. legacy/ inchangé et non tracké.

## Recommandation Step 46B
**Ingestion MVP — dry-run / no-fetch par défaut**, conditionnée par
[`../studies/08_data_provider_decisions/step46B_ingestion_readiness_checklist.md`](../studies/08_data_provider_decisions/step46B_ingestion_readiness_checklist.md) :
créer la structure `data/lake/` (gitignorée), un **adapter provider MVP (Stooq)** offline par
défaut, l'enregistrement `source`+`dataset_snapshot` dans un registre **temporaire** de test,
et les **tests offline** (aucun appel réseau, contrat respecté, no-lookahead). **Aucun
backtest, aucune stratégie, aucune donnée committée.**
