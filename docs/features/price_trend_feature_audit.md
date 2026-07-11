# Price-Trend Feature Audit (Step 60)

_Audit **indépendant** des features réelles Step 59 (SPY/QQQ) avant toute utilisation par un
monitor. Une **seconde implémentation manuelle** (indexation de listes, **n'appelle pas
`calculators.py`**) re-dérive les valeurs et les compare aux sorties Step 59. **Read-only, aucun
fetch, aucun token, aucun régime, aucun signal, aucune stratégie, aucun backtest.**_

## Où

- `src/trading_lab/features/audit.py` — `manual_log_return_from_rows`, `manual_sma_from_rows`,
  `audit_price_trend_feature_values`, dataclasses `FeatureAuditCheck` / `FeatureAuditResult`.

## Pourquoi une 2ᵉ implémentation

Réutiliser les calculateurs Step 50 pour « confirmer » Step 59 ne prouverait rien. L'audit
recalcule **à la main** :

- **return_63d** : `ln(close[ref] / close[ref-63])` où `ref` = index de `reference_bar_date`
  dans les lignes triées par date, offset **positionnel** (jours de bourse) de 63.
- **SMA200** : moyenne des **200 clôtures précédant** `ref` (`rows[ref-200 : ref]`), **barre
  courante exclue** (conforme à la définition Step 48/Step 59).
- **price_above_sma200** : `close[ref] > SMA200`.

## Vérifications (par feature)

`return_value_match` (tol 1e-8), `sma200_value_match` (tol 1e-6), `price_above_sma_match`,
`latest_close_match`, `current_bar_excluded_from_sma`, `source_snapshot_match` (= manifest),
`known_at_caveat` (WARN si non-PIT documenté, FAIL si absent). Plus **no-lookahead** sur les
`FeatureValue` de l'artefact (si présent) : `known_at <= asof`, `event_time <= asof`,
`known_at >= event_time`, `source_snapshot_id` présent.

## Verdict

- **PASS** : toutes valeurs concordent (dans tolérance), no-lookahead propre, **et** known_at PIT.
- **WARN** : concordent + no-lookahead propre **mais** caveat non-PIT documenté (cas MVP actuel).
- **FAIL** : écart return > 1e-8, SMA > 1e-6, mismatch above/snapshot, caveat manquant, ou
  violation de no-lookahead.

## Garde-fous

`audit.py` **n'importe ni `calculators.py` ni le regime monitor** (testé par AST). Aucune série
brute n'est écrite dans les rapports (seuls compteurs/valeurs agrégées). Données du lake restent
gitignorées.

## Recommandation

Si WARN acceptable (concordance + caveat non-PIT documenté) → Step 61 peut calculer les features
prix/risk-appetite restantes pour les 8 ETF. **Toujours aucune classification de régime.**
