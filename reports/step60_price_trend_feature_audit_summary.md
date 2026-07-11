# Step 60 — Real Price-Trend Feature Audit (SPY/QQQ)

_Audit **indépendant** des features Step 59 via une **seconde implémentation manuelle** (sans
réutiliser `calculators.py`). **Aucun fetch, aucun token, aucun régime, aucun signal, aucune
stratégie, aucun backtest.**_

## Verdict global : **WARN** (acceptable)

Les 4 features (SPY/QQQ × return_63d/price_above_sma200) **concordent** avec Step 59 dans la
tolérance ; no-lookahead **propre**. Le WARN vient **uniquement** du caveat non-PIT documenté
(`known_at = fetch_time`). Aucun FAIL → features fiables pour la suite.

## Formules manuelles exactes (indépendantes)

- `return_63d = ln( close[ref] / close[ref-63] )`, offset **positionnel** (jours de bourse),
  `ref` = `reference_bar_date`.
- `SMA200 = mean( close[ref-200 : ref] )` — **barre courante (ref) exclue**.
- `price_above_sma200 = close[ref] > SMA200`.

## Comparaison manuel vs Step 59

| symbole | feature | manuel | Step 59 | delta | tol | statut |
|---|---|---|---|---|---|---|
| SPY | spy_return_63d | 0.0860501375 | 0.08605014 | 2.5e-09 | 1e-8 | WARN |
| SPY | spy_price_above_sma200 | True | True | 1.1e-13 (SMA) | 1e-6 | WARN |
| QQQ | qqq_return_63d | 0.1639978604 | 0.16399786 | 3.5e-10 | 1e-8 | WARN |
| QQQ | qqq_price_above_sma200 | True | True | 0.0 (SMA) | 1e-6 | WARN |

(WARN = valeurs OK, caveat non-PIT documenté.) Détail : `step60_price_trend_feature_audit.json` ;
recalcul : `step60_price_trend_manual_recalc.csv`.

## Fenêtres utilisées

- **SMA200** : `2025-08-20 → 2026-06-05`, **200 lignes**, barre courante `2026-06-08` **exclue** ✓.
- **return 63j** : lookback `2026-03-09` → référence `2026-06-08` (2 clôtures, barre courante =
  point final, incluse — correct pour un rendement).

## No-lookahead

**Propre** : 4 `FeatureValue` (artefact gitignoré) vérifiées — `known_at <= asof`,
`event_time <= asof`, `known_at >= event_time`, `source_snapshot_id` présent. 0 violation.

## Caveat known_at

`known_at_policy = fetch_time_as_known_at_mvp_non_pit`, `point_in_time_caveat=true` → **documenté**
(d'où WARN, pas PASS). Ce ne sont **pas** des vérités point-in-time de production ; un vrai
`known_at` (clôture + délai) / vintages restent nécessaires avant tout backtest causal.

## Lignée

`source_snapshot_id` de chaque feature = snapshot du manifest Step 57 (vérifié) :
SPY `snap_tiingo_83374d3e57bc1995`, QQQ `snap_tiingo_5a05ed8456be2d61`.

## Confirmations

✅ no-fetch · ✅ no-token · ✅ no-regime (module n'importe pas le monitor) · ✅ no-signal ·
✅ no-strategy · ✅ no-backtest · ✅ audit **indépendant** (n'importe pas `calculators.py`).

## Garde-fous Git/données

`git status` ne montre que code/tests/docs/reports ; aucune `data/lake/*`, aucun
`*.db/*.sqlite/*.parquet/*.duckdb` ; aucune valeur de token.

## Tests

`python -m unittest discover -s tests` → **449 OK, 7 skipped** (438 → 449, +11). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Recommandation — Step 61

Verdict WARN acceptable → calculer les features prix/risk-appetite restantes pour les **8 ETF** :
returns 63j (RSP/HYG/TLT/SHY/DBC + SPY/QQQ), `qqq_spy_relative_63d`, `rsp_spy_relative_63d`,
`hyg_tlt_relative_63d`, `shy_spy_relative_63d`, `commodity_return_63d`. **Toujours aucune
classification de régime.**
