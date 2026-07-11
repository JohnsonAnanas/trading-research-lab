# Step 45E — Trading Lab Repo Skeleton Summary

_2026-06-08. Premier **code** du nouveau Trading Lab : uniquement l'infrastructure
(packages, frontières d'import, config, tests de garde-fous, doc). **Aucune stratégie,
aucune donnée, aucun backtest, aucune exécution, aucun broker, aucune DB, aucun fetch.**_

## Ce qui a été créé

```
.gitignore                                  (ignore legacy/, .claude/, data lake, caches)
pyproject.toml                              (package trading-lab, src layout, py>=3.11, stack data déclarée non importée)
README.md                                   (mis à jour : statut squelette + commandes)
src/trading_lab/
  __init__.py
  knowledge/__init__.py
  data/__init__.py
  features/__init__.py
  research/__init__.py
  validation/__init__.py
  portfolio/__init__.py
  reporting/__init__.py
  execution_quarantine/__init__.py
  execution_quarantine/disabled.py          (EXECUTION_ENABLED=False, EXECUTION_STATUS="DISABLED")
tools/check_import_boundaries.py            (checker ast, stdlib, exit 1 sur violation)
tests/
  __init__.py
  test_package_imports.py                   (imports + execution disabled)
  test_import_boundaries.py                 (checker via subprocess : src pass, fixture fail)
  fixtures/import_boundary_bad/trading_lab/
    research/bad_import.py                   (importe execution_quarantine EXPRÈS)
    execution_quarantine/__init__.py
docs/architecture/package_boundaries.md
reports/step45E_lab_skeleton_summary.md     (ce fichier)
```

## Résultats de validation (exécutés)

| Commande | Attendu | Résultat |
|---|---|---|
| `python -m unittest discover -s tests` | tout passe | **4 tests OK, exit 0** |
| `python tools/check_import_boundaries.py src` | exit 0 | **OK, exit 0** (aucune violation) |
| `python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad` | **exit 1** | **exit 1** — capture `research -> execution_quarantine` |

> **Point de contrôle décisif atteint** : le test échoue volontairement sur la fixture de
> mauvais import. La frontière research ║ execution est **structurelle et vérifiée par
> machine**, pas une promesse documentaire.

## Packages créés (8 + quarantaine)

| Package | Rôle | Frontière |
|---|---|---|
| knowledge | doctrine/concepts | autonome |
| data | loaders/catalogue/PIT (futur) | ⊅ research, execution |
| features | contrats de features PIT (futur) | dépend de data ; ⊅ research, execution |
| research | hypothèses/backtests (futur) | ⊅ execution_quarantine, alpaca, broker, order_manager, paper_track |
| validation | gates/métriques (futur) | ⊅ execution |
| portfolio | poids cibles théoriques (futur) | ⊅ broker, execution |
| reporting | rendus md/csv/json (futur) | pas de réseau/exécution |
| execution_quarantine | **isolé, désactivé par défaut** | importé par personne dans research |

Tous **vides** (coquilles + docstrings) : aucune logique métier, aucun import de
pandas/polars/duckdb (déclarés dans pyproject mais non utilisés → tests stdlib-only).

## Garde-fous respectés

- [x] `legacy/` non touché, non tracké (ignoré par git).
- [x] Aucun code legacy copié, aucun Whale Trader lancé.
- [x] Aucun fetch réseau, aucun broker/Alpaca, aucun scheduler.
- [x] Aucune DB, aucune donnée de marché, aucune stratégie.
- [x] Le code créé est générique, neutre, aligné avec les ADR 45D.

## Recommandation Step 45F

**Catalog & Experiment Registry — design + schéma minimal (toujours sans donnée de marché,
sans stratégie).** Conformément à l'ADR-0003 :

- Définir les tables/entités du registre : `thesis`, `hypothesis`, `dataset_snapshot`,
  `source`, `feature_set`, `experiment`, `backtest_run`, `validation_result`, `artifact`,
  `decision` — sous forme de **schéma SQL conceptuel** (fichiers `.sql` ou modèles), pas de
  données.
- Matérialiser un `registry.sqlite` **vide** (schéma seulement) dans le package `data` (ou un
  sous-module catalogue), avec les patterns salvagés du legacy : `run_id` isolation,
  idempotent upsert, provenance.
- Tests : création/inspection du schéma, insertion d'une `thesis`+`hypothesis` factices
  reliées, upsert idempotent — **aucune stratégie, aucune donnée OHLCV/FRED**.
- Garder la frontière : `data`/catalogue ne dépend ni de `research` ni d'`execution`.

Puis 46 (ingestion OHLCV raw + corporate actions + total-return PIT), 47 (ALFRED/FRED
vintages), 48 (feature contract), 49 (backtest harness minimal). **Aucune hypothèse d'edge
testée avant que B1-B6 du first_build_backlog soient verts.**
