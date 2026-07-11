# Step 46D — Data Source Registry Bootstrap Summary

_2026-06-08. Bootstrap **statique** des sources de données P1/P2 + enregistrement dans un
`RegistryStore` temporaire. Aucun fetch, aucune donnée de marché, aucune ingestion, aucune DB
permanente, aucune stratégie._

## Fichiers créés / modifiés

**Créés** : `src/trading_lab/data/sources.py`, `src/trading_lab/data/source_bootstrap.py`,
`tests/test_data_sources.py`, `tests/test_source_bootstrap.py`,
`docs/data/data_source_bootstrap.md`, `reports/step46D_data_source_bootstrap_summary.md`.
**Modifié** : `README.md` (mention sources statiques + bootstrap).

## Sources définies (10)
`stooq_ohlcv_mvp`, `tiingo_ohlcv_actions`, `norgate_survivorship_free`, `crsp_gold_standard`,
`yahoo_crosscheck`, `alpaca_execution_reference`, `fred_macro_latest`, `alfred_macro_vintage`,
`cboe_vix_reference`, `ice_bofa_credit_spreads`.

## Classement par statut
- **approved_mvp** (2) : stooq, tiingo
- **approved_robust** (2) : norgate, alfred
- **reference_only** (2) : crsp, alpaca
- **cross_check_only** (1) : yahoo
- **data_context** (3) : fred, cboe, ice_bofa

## Classement par priorité
- **P1** (3) : stooq, tiingo, alfred
- **P2** (4) : norgate, fred, cboe, ice_bofa
- **P3** (3) : crsp, yahoo, alpaca

## Source MVP
**Stooq** (primaire ETF/liquides) + **Tiingo** (upgrade peu cher, div/splits séparés) →
`approved_mvp`, `survivorship_free=false`.

## Source robuste
**Norgate** (single-name survivorship-free + PIT index membership) → `approved_robust` ;
**ALFRED** pour le macro PIT robuste → `approved_robust` ; **CRSP** gold standard →
`reference_only` (accès institutionnel).

## Rejetées comme source primaire
- **Yahoo** → `cross_check_only` (adjusted opaque non-PIT, ToS).
- **Alpaca** → `reference_only` (IEX partiel → exécution future, **pas** socle historique).
- **FRED latest** → `data_context` (révisé, pas PIT ; utiliser ALFRED).
- **CRSP** → `reference_only` (coût/licence).

## Bootstrap dans registry tempfile
`bootstrap_sources(store)` valide + upsert les 10 sources : **attempted=10, inserted_or_updated=10**,
10 lignes `source`. **Idempotent** (2 runs → 10, pas de doublon). `notes` du `SourceRecord`
encodent status/priority/survivorship/known_at_quality/primary_use/risk. **Aucune table
market-data**, **aucune DB permanente** (registre = tempfile fourni par l'appelant).

## Résultat tests
`python -m unittest discover -s tests` → **81 tests, OK (skipped=7)** (62 antérieurs + 19
nouveaux : 11 data_sources + 8 source_bootstrap). Les 7 skippés restent les tests
parquet/duckdb (pyarrow/duckdb absents).

## Import-boundary
`src` → **exit 0** · fixture bad import → **exit 1** (attendu). `data` ⊅ `research`/`execution`.

## Confirmations
Aucun fetch réseau · aucune donnée de marché réelle · aucune ingestion · aucune DB permanente
committée · aucun parquet permanent · aucun backtest · aucune stratégie · aucun broker/Alpaca
call · aucun scheduler · sources **statiques** uniquement. `git ls-files` → **0**
`*.db/*.sqlite/*.duckdb/*.parquet/data/lake`. legacy intact.

## Recommandation Step 46E — **Source-aware ingestion dry-run**
Intégrer le bootstrap de sources à l'ingestion (46B) : l'ingestion **refuse un provider non
déclaré** ; un provider dont le `status` interdit l'usage historique primaire
(`cross_check_only`, `reference_only` comme Yahoo/Alpaca) est **rejeté** comme source
historique. Stooq (`approved_mvp`) reste OK sur fixture. **Toujours aucun fetch réseau.**
⚠️ Vigilance : ne pas laisser Alpaca redevenir une source historique centrale par facilité —
dans ce lab, Alpaca = référence d'exécution future, pas le socle de recherche.
