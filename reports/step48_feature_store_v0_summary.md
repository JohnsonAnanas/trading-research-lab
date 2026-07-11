# Step 48 — Feature Store v0 + Market Regime Data Requirements

_Squelette du Feature Store v0 (contrats PIT, validation anti-lookahead, registre en mémoire)
+ cahier des charges des features du futur Market Regime Monitor._ **Aucun fetch, aucune donnée
réelle, aucun calcul de feature, aucun backtest, aucune stratégie, aucun broker, legacy intact.**

## Ce qui a été fait

Le but n'était **pas** de calculer des signaux, mais de poser la charpente :

1. **Contrat d'une feature point-in-time** (`contracts.py`) — `FeatureDefinition` /
   `FeatureValue` / `FeatureSetDefinition`.
2. **Registre de définitions** (`registry.py`) — `FeatureRegistry` en mémoire.
3. **Familles de features régime** + **28 définitions statiques** (`definitions.py`).
4. **Validations anti-lookahead** (`validation.py`) — known_at, asof, lignée, hashes déterministes.
5. **Tests sur données synthétiques** (`synthetic.py` + 4 fichiers de tests).

## Fichiers créés / modifiés

**Créés**
- `src/trading_lab/features/{contracts,definitions,registry,validation,synthetic}.py`
- `tests/test_feature_contracts.py`, `tests/test_feature_registry.py`,
  `tests/test_feature_validation.py`, `tests/test_market_regime_feature_requirements.py`
- `docs/features/feature_store_v0.md`, `docs/features/market_regime_feature_requirements.md`
- `reports/step48_feature_store_v0_summary.md`, `reports/step48_market_regime_feature_matrix.csv`,
  `reports/step48_feature_requirements.json`

**Modifiés** — `README.md` (arbo + step), mémoire d'état du projet.

## Nombre de FeatureDefinition créées

**28** définitions (≥ 24 requis), dont **27 `approved`** et **1 `proposed`**
(`sector_dispersion_63d`, bloquée sur un panel ETF sectoriel post-MVP).

## Familles de features couvertes

**10 / 12** peuplées : `price_trend, volatility, credit, rates, liquidity, inflation, breadth,
leadership, risk_appetite, data_quality`. Déclarées mais **vides en v0** : `positioning`
(13F/flows, P4) et `macro_growth` (nowcasts via vintages ALFRED).

## Feature set régime créé

`fs_regime_monitor_v0` (`REGIME_MONITOR_FEATURE_SET_ID`) — bundle des **27 features approved**
(≥ 20 requis), `definition_hash` déterministe, `purpose` = inputs PIT du futur monitor.
Construit par `build_default_registry()`.

## Top données critiques identifiées

1. **ALFRED vintages** (HY/IG OAS, WALCL/RRP/TGA net liquidity, NFCI) — **vintages obligatoires**
   pour la PIT-safety (jamais FRED latest sur ces séries révisables).
2. **Prix Stooq/Tiingo** (SPY/QQQ/RSP/HYG/TLT/SHY/DBC).
3. **CBOE VIX + VIX3M** (niveau + term structure).
4. **FRED latest** (DGS10/DGS2/T5YIE/SOFR — quasi-final, à vérifier).

Précurseurs de transition prioritaires (blueprint) : **HY OAS**, **courbe 10y-2y**,
**VIX term structure**, **net liquidity**, **breadth**.

## Tests + skipped

`python -m unittest discover -s tests` → **157 tests OK, 7 skipped** (skips = parquet/duckdb
optionnels absents). Passage 111 → 157 (**+46** : 4 fichiers de tests features).

## Import-boundary

- `python tools/check_import_boundaries.py src` → exit **0** (aucune violation ;
  `features` ⊅ `research`/`execution_quarantine`, importe uniquement `data`).
- `... tests/fixtures/import_boundary_bad` → exit **1** (violation attendue).

## Confirmation contraintes

✅ Aucun fetch réseau. ✅ Aucune donnée réelle (valeurs synthétiques `snap_synthetic_test`).
✅ Aucun calcul de feature sur le marché. ✅ Aucun backtest / stratégie / broker / Alpaca /
scheduler. ✅ Legacy intact. ✅ Aucune DB/parquet committé. ✅ `git status` propre attendu après
commit.

## Recommandation Step 49

**Market Regime Monitor — design-only / synthetic-only** : classifieur **read-only** sur
`FeatureValue` **synthétiques** (jamais de vrai calcul marché), définition des **états** et des
**transitions**, tests de logique sur scénarios synthétiques. ⚠️ Point de vigilance : ne pas
laisser le monitor devenir un indicateur de marché déguisé tant que l'ingestion réelle + le
calcul PIT des features n'existent pas.
