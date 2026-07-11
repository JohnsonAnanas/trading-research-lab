# ADR-0003 — Experiment Registry

_Statut : ACCEPTED (DRAFT_V1) — 2026-06-08. Contexte : 45C D7/R8 — la convention `stepNN`
a produit **116 rapports** non requêtables, 2 copies du projet, pas de moyen de comparer ni
de rejouer. On remplace les fichiers datés par un **registre requêtable**._

## Décision retenue

Un **registre d'expériences relationnel** (SQLite/DuckDB) où chaque entité est traçable,
versionnée et reliée. Une expérience devient une **ligne requêtable**, pas un fichier `stepNN`.

## Schéma conceptuel

```
thesis ──< hypothesis ──< experiment >── dataset_snapshot
                              │     └──< feature_set
                              ├──< backtest_run ──< validation_result
                              ├──< artifact
                              └──< decision
```

| Entité | Rôle | Champs minimum |
|---|---|---|
| **thesis** | l'idée d'edge et son mécanisme | id, narrative, mechanism, axis (cf backlog), status, created_at |
| **hypothesis** | énoncé falsifiable d'une thèse | id, thesis_id, statement, invalidation_rule, benchmark, horizon, universe |
| **dataset_snapshot** | jeu de données figé (versions exactes) | id, datasets[]@version, asof_policy, content_hash, known_at_max |
| **feature_set** | features utilisées + versions | id, features[]@version, definition_hashes, lineage_ref |
| **experiment** | une exécution de recherche | id, hypothesis_id, dataset_snapshot_id, feature_set_id, params, status, created_at |
| **backtest_run** | un run du moteur backtest | id, experiment_id, engine_version, cost_model@version, window(s), seed |
| **validation_result** | verdict d'un gate | id, backtest_run_id, gate, metrics, walk_forward, regime_splits, multiple_testing |
| **artifact** | sorties (équity curve, rapport, CSV) | id, experiment_id, type, path, content_hash |
| **decision** | décision humaine de gate | id, experiment_id, from_status, to_status, rationale, who, when |

**Champs minimum pour qu'une expérience soit auditée et comparable** : `hypothesis_id`,
`dataset_snapshot_id` (versions exactes), `feature_set_id`, `params`, `cost_model@version`,
`benchmark`, `windows/regime_splits`, `metrics`, `gate/status`, `decision.rationale`. Sans
eux, l'expérience est **non comparable** et donc invalide.

## Statuts d'expérience (cycle de vie)

| Statut | Sens | Gate correspondant (cf [`../03_research_protocol/edge_validation_gates.md`](../03_research_protocol/edge_validation_gates.md)) |
|---|---|---|
| **IDEA** | observation + intuition | IDEA |
| **DATA_READY** | données disponibles, point-in-time, univers défini | DATA_READY (après THESIS) |
| **RESEARCH_READY** | hypothèse falsifiable + design de test figés | THESIS validé, prêt à tester |
| **BACKTESTED** | in/out-of-sample exécutés, net de coûts | BACKTEST_CANDIDATE |
| **ROBUSTNESS_TESTED** | walk-forward + régimes + multiple-testing passés | ROBUSTNESS_CANDIDATE |
| **WATCHLIST** | observé live sans capital (shadow/paper) | SHADOW_CANDIDATE / PAPER_CANDIDATE |
| **CAPITAL_CANDIDATE** | dossier complet, prêt pour décision capital (GO humain) | CAPITAL_CANDIDATE |
| **RETIRED** | tué à n'importe quelle étape, raison documentée | RETIRED |

> Note : ces 8 statuts (demandés en 45D) sont le **cycle d'expérience** ; ils mappent sur les
> 9 gates de 45B. RESEARCH_READY fusionne THESIS+design ; WATCHLIST couvre SHADOW+PAPER.
> Le franchissement vers CAPITAL_CANDIDATE/capital exige une `decision` humaine tracée.

## Remplacement de stepNN

| Avant (legacy) | Après (registre) |
|---|---|
| `reports/step29_volcut_refinement.md/.csv/.json` | une `experiment` + ses `backtest_run`/`validation_result`/`artifact` |
| nom de fichier = identité | `id` + `hypothesis_id` + lineage |
| « quelles hypothèses sur l'axe macro ? » = grep 116 fichiers | requête SQL sur `thesis.axis` |
| comparer 2 candidats = ouvrir 2 md | `SELECT … WHERE gate='ROBUSTNESS_TESTED'` |
| rejouer = impossible (données non figées) | `dataset_snapshot@version` rejouable |

On **réutilise** le socle d'audit `runs`/`run_id` du legacy (45C SALVAGE) comme table
technique sous-jacente ; le registre est la couche métier au-dessus.

## Comment relier expérience → thèse → données → features → résultats → décision

C'est le **lineage** (cf [`data_lineage_model.md`](data_lineage_model.md)) :

```
thesis(axis=macro_liquidity)
  └─ hypothesis(HY OAS stress -> reduce equity)
       └─ experiment(params, …)
            ├─ dataset_snapshot(OHLCV@v3, FRED_HYOAS@v7, asof_policy)
            ├─ feature_set(hy_oas_z@v2, equity_mom@v1)
            ├─ backtest_run(engine@v1, cost_model@v1, windows=[full,2022,rolling])
            │    └─ validation_result(gate=ROBUSTNESS, walk_forward=2/3, …)
            ├─ artifact(equity_curve.parquet@hash, report.md@hash)
            └─ decision(WATCHLIST -> RETIRED, rationale="WF 1/3 fold", who=Damien)
```

Toute ligne du registre pointe vers des **versions exactes** ⇒ auditable et reproductible.

## Pourquoi / alternatives rejetées

- **Pourquoi** : sans registre, on recrée le tas de scripts (R8). Le registre rend la
  recherche **cumulative** (on ne re-teste pas une impasse) et **honnête** (on voit combien
  d'hypothèses ont été testées → multiple-testing).
- **Rejeté — convention de nommage `stepNN`** : a explosé (116 fichiers), non requêtable.
- **Rejeté — MLflow/W&B complet** : sur-dimensionné pour un lab solo ; on prend l'idée
  (tracking) sans la dépendance lourde. Réévaluable plus tard.
- **Rejeté — un fichier YAML par expérience** : mieux que stepNN mais pas requêtable/joignable.
