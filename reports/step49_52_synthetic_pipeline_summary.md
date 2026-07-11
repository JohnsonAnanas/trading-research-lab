# Step 49-52 — Synthetic Research Pipeline v0

_Un seul bloc cohérent : générer des séries synthétiques → calculer des features PIT sans
lookahead → classifier des régimes synthétiques → valider les contraintes de temps →
enregistrer une expérience dans le registre → produire un rapport. **Aucune donnée réelle,
aucun réseau, aucune stratégie, aucun backtest, aucun signal de trading, aucun ordre.**_

## Ce qui a été construit

| Part | Module | Rôle |
|---|---|---|
| 49 | `validation/regime_states.py`, `regime_monitor.py`, `regime_scenarios.py` | 13 régimes, classifieur **read-only** rule-based, 13 scénarios synthétiques |
| 50 | `features/time_series.py`, `calculators.py` | séries synthétiques PIT + 9 calculateurs no-lookahead |
| 51 | `validation/no_lookahead.py` | harnais anti-lookahead (5 types de violations) |
| 52 | `research/synthetic_run.py` | run d'« expérience » synthétique de bout en bout + registre tempfile |

## Pourquoi toujours pas de données réelles

Le but de ce pack est de **prouver l'architecture** (PIT, no-lookahead, classification, lignée,
registre, rapport) sur des données **synthétiques** maîtrisées, avant de brancher quoi que ce
soit de réel. On évite ainsi d'« inventer l'architecture en chemin » lors du premier vrai fetch.
Le premier fetch réel reste **hors scope** et **sous GO explicite** (cf Step 53).

## Market Regime Monitor — statut

12 régimes + `unknown`. Règles **simples, transparentes, rule-based** ; seuils **illustratifs,
non calibrés, aucune optimisation**. Un régime n'est retenu que si sa **signature** (poids 3)
se déclenche ; sinon `sideways_choppy` (sans direction) ou `unknown` (trop peu d'inputs).
`RegimeClassification.is_trade_signal` est **toujours False** ; `explain()` rappelle que ce
n'est **pas** un signal de trading et **ne décrit pas le marché réel**. Les **13/13 scénarios**
classent vers le régime attendu (cf `step49_synthetic_scenario_results.csv`).

## Feature Calculators — statut

9 calculateurs (`simple_return`, `log_return`, `simple_moving_average`, `price_above_sma`,
`change_over_window`, `spread`, `ratio`, `zscore`, `realized_volatility`). Ils ne lisent que les
points **visibles à `asof_date`** (`known_at <= asof`), excluent la barre courante quand requis
(moyennes/zscore), lèvent `InsufficientHistoryError` sur historique insuffisant, et sont
déterministes. **Aucun pandas, aucune donnée réelle.** Spéc : `step50_feature_calculator_spec.csv`.

## No-Lookahead Harness — statut

Détecte `known_at_after_asof`, `event_time_after_asof`, `known_at_before_event_time`,
`missing_source_snapshot_id`, et `current_bar_leakage`. `assert_no_lookahead` lève
`LookaheadError`. Détail + limites : `step51_no_lookahead_validation_report.md`.

## Research Run Skeleton — statut

`run_synthetic_regime_experiment(registry_path, scenario_name)` : build série → calcule une
feature → valide no-lookahead → classifie → écrit `source` / `dataset_snapshot` /
`feature_set` / `thesis` / `hypothesis` / `experiment` / `artifact` dans un `RegistryStore`
**tempfile** → renvoie un résumé. `is_trade_signal=False`. Scénario inconnu → `ValueError`
clair. **Aucune DB permanente.**

## Tests

`python -m unittest discover -s tests` → **298 tests OK, 7 skipped** (skips = parquet/duckdb
optionnels). Passage 157 → 298 (**+141**). Import-boundary : `src` exit 0, `import_boundary_bad`
exit 1 (attendu). `research` n'importe rien de broker/execution ; `validation`/`features`
n'importent pas `execution_quarantine`.

## Confirmation contraintes

✅ no-fetch · ✅ no-real-data · ✅ no-broker/Alpaca · ✅ no-scheduler · ✅ no-strategy ·
✅ no-backtest · ✅ no-trading-signal (`is_trade_signal=False` partout) · ✅ no-order ·
✅ legacy intact · ✅ aucune DB/parquet committé.

## Prochain — Step 53

**Real P1 data dry-run planning** : pas encore de fetch, mais implémenter un **objet plan de
fetch** + un **plan de requête spécifique par source** ; puis **un seul fetch Stooq explicite**,
seulement **après GO** de Damien.
