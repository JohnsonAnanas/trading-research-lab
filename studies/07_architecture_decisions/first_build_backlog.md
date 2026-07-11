# First Build Backlog

_DRAFT_V1 — 2026-06-08. Le premier backlog de **construction** du lab, dérivé des ADR 45D.
**Aucune stratégie.** On bâtit le socle (squelette → catalogue → données → features →
harnais) avant toute recherche d'edge. Chaque item a des **acceptance criteria** chiffrés/
vérifiables. Les items eux-mêmes contiendront du code — mais **pas en 45D** ; ici on ne fait
que les spécifier._

## Ordre recommandé

| Step | Item | But | Code ? |
|---|---|---|---|
| **45E** | B1 — Squelette repo lab | Structure de packages, zéro logique trading | oui (futur) |
| **45F** | B2 — Catalogue + registre | Métadonnées requêtables, registre d'expériences vide | oui (futur) |
| **46** | B3 — Ingestion OHLCV propre | Raw + corporate actions + total-return PIT | oui (futur) |
| **47** | B4 — Ingestion ALFRED/FRED vintage | Macro vintage-aware | oui (futur) |
| **48** | B5 — Feature contract | 1ʳᵉ feature versionnée, no-lookahead, testée | oui (futur) |
| **49** | B6 — Backtest harness minimal | Moteur no-lookahead salvagé, sans stratégie | oui (futur) |

---

## B1 — Squelette repo lab (Step 45E)
- **Scope** : créer les packages de [`adr_0004_research_execution_boundary.md`](adr_0004_research_execution_boundary.md)
  (knowledge/data/features/research/validation/portfolio/execution_quarantine/reporting),
  vides, avec les règles de dépendance ; packaging (pyproject) avec **pandas/polars + pyarrow
  + duckdb** ; lint d'imports interdisant `research → execution_quarantine`.
- **Pas de** : logique trading, stratégie, ingestion, ordre.
- **Acceptance criteria** :
  - [ ] Les 8 packages existent, importables, vides de logique métier.
  - [ ] Un test de lint échoue si `research` importe `execution_quarantine` ou un broker.
  - [ ] `execution_quarantine` est désactivé par défaut (aucun chemin actif sans flag explicite).
  - [ ] `pyproject` déclare la stack data ; environnement reproductible (lock).
  - [ ] Zéro dépendance réseau au chargement.

## B2 — Catalogue + registre (Step 45F)
- **Scope** : matérialiser `catalog.duckdb` (vues vides) + `registry.sqlite` avec le schéma de
  [`adr_0003_experiment_registry.md`](adr_0003_experiment_registry.md) (thesis/hypothesis/
  dataset_snapshot/feature_set/experiment/backtest_run/validation_result/artifact/decision) ;
  réutiliser les patterns salvagés (run_id, idempotent upsert, provenance — 45C).
- **Acceptance criteria** :
  - [ ] Le schéma du registre est créé, requêtable (SELECT sur les 9 tables).
  - [ ] On peut insérer une `thesis` + `hypothesis` factices et les relier.
  - [ ] Upsert idempotent vérifié (2 insertions = 1 ligne).
  - [ ] Aucune table d'exécution (`orders`/`positions`) accessible depuis `research`.

## B3 — Ingestion OHLCV propre (Step 46)
- **Scope** : ingérer le **raw** OHLCV (parquet immuable, hashé) + corporate actions
  (announce_date/ex_date) ; reconstruire une vue **total-return PIT-correcte** ; référentiel
  instruments/listings.
- **Pas de** : feature, signal, stratégie.
- **Acceptance criteria** :
  - [ ] Raw bars stockés immuables avec `known_at`, `ingest_time`, `content_hash`, provenance.
  - [ ] Corporate actions stockées avec `announce_date`(known_at) ≠ `ex_date`(event_time).
  - [ ] La vue total-return ne **jamais** applique un ajustement avant son `announce_date`
        (test no-lookahead).
  - [ ] Univers défini au niveau `instrument_id` (pas ticker) ; au moins un cas de
        ticker/listing avec `valid_from/valid_to`.
  - [ ] Lineage source→raw→staged→curated traçable pour ≥1 instrument.

## B4 — Ingestion ALFRED/FRED vintage (Step 47)
- **Scope** : ingérer des séries FRED en **vintages** (ALFRED) : une ligne par
  `(series_id, period, known_at, value)` ; health/gap checks (pattern salvagé `macro_data`).
- **Acceptance criteria** :
  - [ ] ≥1 série révisable stockée avec ≥2 vintages distincts pour la même période.
  - [ ] Une requête ASOF à `t` renvoie la valeur **connue à t**, pas la révision postérieure
        (test vintage).
  - [ ] Valeurs manquantes marquées MISSING, **jamais** fabriquées.
  - [ ] `publication_lag` documenté par série.

## B5 — Feature contract (Step 48)
- **Scope** : définir le **contrat de feature** (name, version, definition_hash, inputs@version,
  `known_at` hérité) + implémenter 1-2 features simples no-lookahead (ex. `spy_mom_63d`,
  `hy_oas_z`) sur le socle B3/B4.
- **Pas de** : stratégie ; juste des features.
- **Acceptance criteria** :
  - [ ] Toute feature porte un `known_at` ; refus à la construction si absent.
  - [ ] Feature versionnée + `definition_hash` ; recalcul déterministe (même hash → même valeur).
  - [ ] Test ASOF-monotonie : ajouter des données `known_at > t` ne change pas la feature à t.
  - [ ] Lineage feature→inputs@version traçable.

## B6 — Backtest harness minimal (Step 49)
- **Scope** : adapter le moteur backtest **no-lookahead** salvagé (45C : `sweep_runner`/
  `confirmation`/`metrics`), découplé de la thèse whale, branché sur le cost model
  (`strategy_costs`) ; exécute une stratégie **triviale de référence** (ex. buy-and-hold,
  ou règle SMA200 sur SPY) — pas un edge, juste pour valider le harnais.
- **Pas de** : recherche d'edge, optimisation de paramètres.
- **Acceptance criteria** :
  - [ ] Le harnais produit P&L net de coûts + métriques (Sharpe/CAGR/DD) correctes.
  - [ ] No-lookahead garanti par construction (décision t, exécution t+1) + test dédié.
  - [ ] Un `experiment` + `backtest_run` + `validation_result` + `artifact` sont écrits au
        registre, reliés à un `dataset_snapshot` figé.
  - [ ] Le même run rejoué avec le même snapshot donne un résultat **identique** (reproductibilité).
  - [ ] Coûts/slippage/turnover présents dans le rapport (sinon le run est marqué incomplet).

---

## Règle transverse du backlog
> Chaque item est **infrastructure**, pas stratégie. On ne teste **aucune** hypothèse d'edge
> avant que B1-B6 soient verts. La première vraie hypothèse (axe macro/régime, cf
> [`../05_experiment_backlog/research_axes_backlog.md`](../05_experiment_backlog/research_axes_backlog.md))
> ne démarre qu'après — selon le protocole [`../03_research_protocol/hypothesis_protocol.md`](../03_research_protocol/hypothesis_protocol.md).
