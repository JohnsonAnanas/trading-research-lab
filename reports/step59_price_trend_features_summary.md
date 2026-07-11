# Step 59 — First Real Price-Trend Features (SPY/QQQ)

_Premières features **réelles** depuis le lake Tiingo (Step 57R), audit Step 58 = WARN acceptable.
Famille `price_trend`, **SPY/QQQ uniquement**. **Aucun régime, aucun signal, aucune stratégie,
aucun backtest, aucun fetch, aucun token.**_

## Source & précondition

- Manifest : `reports/step57_first_tiingo_fetch_manifest.json` (fetch Tiingo 8/8, 1616 lignes/inst.).
- Audit qualité : `reports/step58_data_quality_audit.json` → **WARN** (gaps fériés only, 0 FAIL) →
  autorisé.
- Données lues depuis `data/lake/tiingo/...` (gitignoré). Aucune nouvelle donnée.

## asof_date (décision)

**`2026-06-09`** = date de fetch = date `known_at` des barres (MVP non-PIT). Barre de référence
(dernier close disponible) = **2026-06-08**. Voir caveat known_at plus bas.

## Valeurs réelles (latest) — descriptif, PAS un signal

| feature | valeur |
|---|---|
| `spy_return_63d` (ln 63j) | **+0.08605** (≈ +8,6 %) |
| `spy_price_above_sma200` | **true** (close 739.22 > SMA200 683.93) |
| `qqq_return_63d` (ln 63j) | **+0.16400** (≈ +16,4 %) |
| `qqq_price_above_sma200` | **true** (close 716.07 > SMA200 621.82) |

> ⚠️ Ce sont des **mesures de features**, pas une interprétation de marché. Aucune mention
> « risk-on », « buy », « sell » ou « régime actuel » : ce step calcule des nombres, il
> n'interprète rien. Matrice : `step59_price_trend_feature_matrix.csv` ; latest :
> `step59_price_trend_feature_latest.json`.

## Caveat known_at

`known_at_policy = fetch_time_as_known_at_mvp_non_pit` ; `point_in_time_caveat=true` ;
`source_is_non_pit_mvp=true`. Toutes les barres ne sont « connues » qu'à l'heure du fetch →
la date de décision est la date de fetch. **Premières features réelles, PAS une vérité
point-in-time de production** : un vrai `known_at` (clôture + délai) / des vintages restent
nécessaires avant tout backtest causal.

## Confirmations

- ✅ no-fetch · ✅ no-token (lu nulle part ici) · ✅ no-strategy · ✅ no-backtest · ✅ no-signal ·
  ✅ **no-regime output** (le module n'importe pas le regime monitor) · ✅ `is_trade_signal=False`.
- Calculateurs Step 50 : `log_return` (return 63j), `simple_moving_average`/`price_above_sma`
  (SMA200, barre courante exclue), filtrage no-lookahead `known_at <= asof`.

## Artefact features (gitignoré)

`data/lake/features/price_trend/step59_price_trend_features.jsonl` (4 `FeatureValue`) — **non
committé** (`/data/` gitignoré). Seuls le latest JSON + la matrice CSV (agrégats) sont versionnés.

## Garde-fous Git/données

`git status` ne montre que code/tests/docs/reports ; aucune `data/lake/*`, aucun
`*.db/*.sqlite/*.parquet/*.duckdb` ; aucune valeur de token nulle part.

## Tests

`python -m unittest discover -s tests` → **438 OK, 7 skipped** (421 → 438, +17). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Recommandation — Step 60

**Feature data quality / PIT audit** : revérifier les features calculées contre des formules
manuelles indépendantes (recompute return/SMA à la main sur quelques dates), valider le
no-lookahead sur les `FeatureValue` réelles (harnais Step 51), inspecter les fenêtres SMA/return.
**Toujours aucune classification de régime** tant que cet audit de features n'est pas passé.
