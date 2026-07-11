# Cross-Asset Feature Audit (Step 62)

_Audit **indépendant** des 14 features Step 61. Une **seconde implémentation manuelle**
(indexation de listes — **n'importe ni `calculators.py` ni le regime monitor**) re-dérive chaque
return, relative, l'alias commodity et les booléens SMA200, et les compare à Step 61. **Read-only,
aucun fetch, aucun token, aucun régime, aucun signal, aucune stratégie, aucun backtest.**_

## Où

- `src/trading_lab/features/cross_asset_audit.py` — `manual_log_return`, `manual_sma`,
  `manual_relative`, `audit_cross_asset_features`, dataclasses
  `CrossAssetFeatureAuditCheck` / `CrossAssetFeatureAuditResult`.

## Formules manuelles (indépendantes)

- return 63j : `ln(close[ref] / close[ref-63])`, offset positionnel (jours de bourse).
- relative : `left_return - right_return`.
- commodity alias : `commodity_return_63d == dbc_return_63d` (et == `ln(DBC[t]/DBC[t-63])`).
- SMA200 : `mean(close[ref-200 : ref])`, **barre courante exclue** ; `above = close[ref] > SMA200`.

## Vérifications par feature

Valeur (tol returns/relatives **1e-8**, SMA **1e-6**, booléens **exacts**), lignée
`source_snapshot_id` (= manifest ; relatives = `"<left>+<right>"`), caveat known_at, et
no-lookahead sur l'artefact (`known_at <= asof`, `event_time <= asof`, `known_at >= event_time`,
`source_snapshot_id` présent).

## Verdict

- **PASS** : tout concorde, no-lookahead propre, known_at PIT.
- **WARN** : tout concorde + no-lookahead propre **mais** caveat non-PIT documenté (cas MVP).
- **FAIL** : écart return/relative > 1e-8, SMA > 1e-6, mismatch booléen/alias/snapshot, caveat
  manquant, ou violation no-lookahead.

## Indépendance

`cross_asset_audit.py` **n'importe ni `calculators.py` ni `regime_monitor`** (vérifié par AST).
Aucune série brute n'est écrite dans les rapports (compteurs/valeurs agrégées). Lake gitignoré.

## Recommandation

Si WARN acceptable → Step 63 : commencer la **planification d'acquisition macro/taux/crédit**
(ALFRED/FRED/VIX) avec caveats PIT/vintage. **Toujours aucun regime monitor.**
