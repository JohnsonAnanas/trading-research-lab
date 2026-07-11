# Step 45C — Legacy Code Salvage Audit Summary

_2026-06-08. Audit documentaire de `legacy/whale_trader/` (lecture seule). Aucun code
exécuté, aucun test lancé, aucun fichier legacy modifié. 8 livrables créés._

## Executive Summary

Le code legacy est **techniquement sain mais épistémiquement daté** : propre, bien testé
(816 tests), mais bâti pour une thèse (whale single-name) réfutée et un univers (QQQ/GLD,
1 fenêtre bull) abandonné. L'audit a couvert **65 composants** (57 modules de code +
8 ensembles infra/non-code), ~30 000 lignes de package (notable : **pur Python, sans
pandas/numpy**) et ~14 000 lignes de tests, via 7 agents de lecture parallèles + lectures
directes. Verdict : **23 SALVAGE, 14 REFACTOR, 23 REFERENCE_ONLY, 5 DROP, 0 UNKNOWN.**
Les vraies pépites : le **moteur backtest no-lookahead** (`sweep_runner`/`confirmation`/
`metrics`, no-lookahead prouvé), les **garde-fous paper-only** (`alpaca_client`/`config`/
`paper_track`), l'**ingestion FRED** (`macro_data`/`liquidity_data`), le **cost model**
(`strategy_costs`), les **guards risque** et l'**analytics shadow** (`shadow_monitor`). À
l'inverse, les **78 stratégies (0 promue)**, la thèse whale et toute la couche scoring single-
name sont REFERENCE/DROP. Le danger principal n'est pas un bug, c'est d'**hériter de la thèse
morte par accident** en récupérant trop. Trois décisions d'architecture dominent la suite :
**point-in-time généralisé**, **frontière research/execution structurelle**, **registre
d'expériences** (à la place de la convention `stepNN` qui a produit 116 rapports).

## Inventory Coverage

Lu en read-only : `README.md`, `pyproject.toml`, `config.yaml`, `requirements.txt`,
`models.py` ; tout le package (`data/`, `storage/`, `backtest/`, `experiments/`,
`execution/`, `risk/`, `scoring/`, `monitoring/`, `research/` 22 modules, structure de
`cli.py`) ; `tests/` (48 fichiers, inventaire) ; `reports/step39_research_closeout.md`,
`reports/step39_strategy_registry.csv`, et les noms/contenus des séries step43/44.
Côté nouveau lab : la vision, les principes, la data map, les backtest standards, le
blueprint et les legacy_lessons (45B). **Couverture estimée : ~100 % des modules du package.**

## Salvage Decisions

| Décision | Count | Sens |
|---|---|---|
| **SALVAGE** | 23 | Récupérable conceptuellement et techniquement presque tel quel |
| **REFACTOR** | 14 | Utile mais à extraire/découpler/nettoyer sérieusement |
| **REFERENCE_ONLY** | 23 | Garder comme doc/spec historique, pas comme code à reprendre |
| **DROP** | 5 | À abandonner (thèse morte, scripts, venv, stepNN, types whale) |
| **UNKNOWN** | 0 | Couverture complète, aucune zone non auditée |
| **Total** | **65** | 57 modules code + 8 ensembles infra/non-code |

## Top Salvage Candidates (Top 10)

1. **`backtest/sweep_runner.py`** — moteur backtest no-lookahead prouvé (bars<asof, entrée barre suivante). *La pépite.*
2. **`backtest/confirmation.py`** — feature builder no-lookahead + overlays génériques.
3. **`backtest/metrics.py`** — Sharpe/Sortino/CAGR/DD corrects.
4. **`research/strategy_costs.py`** — cost model (bps, turnover→drag) + verdict gates net-de-coût.
5. **`research/macro_data.py`** — ingestion FRED PIT, no-fabrication (donnée P1 du lab).
6. **`research/liquidity_data.py`** — net-liquidity (WALCL−RRP), reuse du plumbing FRED.
7. **`research/shadow_monitor.py`** — analytics equity-curve no-lookahead, pur, sans couplage.
8. **`risk/portfolio_guard.py` + `position_sizer.py` + `trailing_stop_manager.py`** — guards risque génériques.
9. **`execution/alpaca_client.py`** — forteresse paper-only (crash si non-paper, LIVE non implémenté).
10. **`monitoring/logger.py`** + **types d'exécution de `models.py`** (Order/Position/TradeSignal) — secret-mask + domaine générique.

## Top Refactor Candidates (Top 10)

1. **`research/paper_track.py`** — chaîne de validators (whitelist+cap$100k+univers+fraîcheur), paramétrer l'univers.
2. **`research/drift_monitor.py`** — concept drift shadow-vs-actual, remplacer MANAGED_UNIVERSE.
3. **`research/regime_lab.py`** — extraire feature engine régime + harnais period-metrics + gates ; dropper les stratégies.
4. **`storage/database.py`** — extraire run_id/idempotent-upsert/provenance ; repenser stockage (parquet+catalogue).
5. **`research/opportunity_intel.py`** — moteur radar réutilisable, redéfinir les 14 thèses pour le nouvel univers.
6. **`config.py`** — extraire loader générique + garde paper-only ; jeter les clés whale.
7. **`cli.py`** — décomposer le monolithe 4552 l. en groupes de commandes par couche.
8. **`scoring/signal_engine.py`** — extraire le filtre d'univers + le market-context builder.
9. **`research/shadow_strategies.py` + `shadow_daily.py`** — dispatcher de règles + moteur d'alertes, seuils en config.
10. **`monitoring/reports.py` + `execution/order_manager.py`/`paper_trader.py`** — renderer configurable + exec générique découplée.

## Drop Decisions (Top 10)

1. **Thèse whale single-name comme cœur** (réfutée Phase 13/14).
2. **`scoring/whale_score.py`** + **types whale de `models.py`** (WhaleEvent/EventSource/…).
3. **~78 corps de stratégies** (0 promue) comme stratégies (l'infra de test reste).
4. **Scripts scheduler** (`run_daily*`, `register_windows_scheduler`, `setup_alpaca`) — source du dual-copy/MAX_PATH/tâche désactivée.
5. **Convention `stepNN`** comme système de gestion (116 rapports) → registre d'expériences.
6. **Anciennes DBs comme sources de vérité** (whale-shaped, biaisées) → archive read-only.
7. **`.venv` legacy** → env propre (avec pandas/pyarrow absents du legacy).
8. **Tout code mêlant signal/backtest/exécution** (paper_trader inline, cli monolithe).
9. **Toute logique non point-in-time** au-delà des prix.
10. **Obsession paper-track** (le garde-fou reste, l'obsession part).

## Main Risks (Top 10)

1. **Absence de point-in-time généralisé** (critique) — lookahead garanti sur fundamentals/estimates si récupéré naïvement.
2. **Thèse whale enracinée** dans models/scoring/cli — récupérer le mauvais bloc réimporte la thèse morte.
3. **Mélange research/execution** — paper_trader appelle le signal engine inline.
4. **Couplage QQQ/GLD/phase16** dans toute la couche research (univers hardcodé).
5. **Tests verts qui valident l'ancien monde** — fausse confiance (green ≠ pertinent).
6. **Pas de stack data** (pur Python sans pandas/numpy) — plafond de verre pour options/panels.
7. **Lookahead résiduel hors backtest** — features research à auditer une par une.
8. **DB multiples + stepNN** — fragmentation, pas de registre requêtable.
9. **Dépendance Alpaca** (data ET exécution, feed IEX partiel).
10. **Data quality du backtest** — dividendes absents, slippage optimiste, survivorship, fenêtre unique bull.

## Patterns To Keep (Top 10)

1. **No-lookahead** (bars<asof, décision t / exécution t+1, filing_time).
2. **Garde-fous paper-only** (crash non-paper, LIVE non implémenté, DRY_RUN défaut).
3. **Chaîne de validators découplée** (whitelist+cap+univers+fraîcheur, renvoie une raison).
4. **Audit trail / run_id isolation** + compteurs de garde.
5. **Shadow observation** (écrire seulement les tables d'observation, jamais l'exécution).
6. **Provenance + no-fabrication** (real/synthetic, MISSING explicite).
7. **Data freshness checks** (staleness ≤ N weekdays ; cache-bars AVANT shadow).
8. **Labels de verdict / gates** (KEEP/KILL/PAPER_CANDIDATE, reclassés au cost stress).
9. **Modes dry-run / fetch explicites** (read-only par défaut, `--apply` pour persister).
10. **GO humain pour l'exécution** + séparation research/execution.

## Architecture Implications

La discipline du legacy (no-lookahead, garde-fous, audit) doit devenir **structurelle**, pas
conventionnelle. Couches séparées avec **frontière dure research║execution**. Stockage
probable : **parquet (séries/features) + catalogue duckdb/SQLite (métadonnées/registre)**,
avec pandas/polars/pyarrow (absents du legacy), en gardant run_id/idempotent-upsert/provenance.
**Registre d'expériences** requêtable au lieu de `stepNN`. **Versioning** données (partitions
immuables + hash) et features (définition+version+lineage). **Point-in-time bitemporel**
obligatoire. Auditabilité = lineage décision→signal→feature@version→donnée@version→source.
`studies/` est la knowledge layer ; le lien manquant est de **relier chaque expérience à une
thèse**. Détail : [`../studies/06_legacy_audit/new_lab_architecture_implications.md`](../studies/06_legacy_audit/new_lab_architecture_implications.md).

## Recommended Step 45D

**Step 45D = First Architecture Decision + P1 Data Foundation (toujours no-code stratégie).**

Trancher, dans l'ordre :
1. **Point-in-time** (modèle bitemporel) — décision n°1.
2. **Stockage** — parquet + catalogue, adopter pandas/polars + pyarrow.
3. **Registre d'expériences** — remplace `stepNN`, réutilise l'audit `runs`.
4. **Frontière research/execution** — packages séparés + forteresse paper-only + validators récupérés.
5. **Premier noyau salvagé** (vague 1 de [`../studies/06_legacy_audit/refactor_candidates.md`](../studies/06_legacy_audit/refactor_candidates.md)) :
   moteur backtest no-lookahead, ingestion FRED, data ingestion PIT, gates — adaptés et découplés.
6. **Socle données P1** : OHLCV survivorship-free + FRED (ALFRED vintages), sans aucune stratégie.

Après 45D : fondation data + moteur de test fiables → la première **vraie hypothèse**
(axe macro/régime, cf [`../studies/05_experiment_backlog/research_axes_backlog.md`](../studies/05_experiment_backlog/research_axes_backlog.md))
pourra être testée selon le protocole. **Pas avant.**

---

### Validation (garde-fous du step)

- [x] Aucun fichier legacy modifié, déplacé ou supprimé.
- [x] Aucune DB modifiée (lecture seule).
- [x] Aucun test lancé (pytest jamais invoqué — aurait écrit des temp dirs dans legacy).
- [x] Aucun daily-ops / paper-track / fetch / ordre Alpaca.
- [x] Aucun git reset/clean.
- [x] Aucun code exécutable créé — uniquement 7 markdown + 1 CSV.
- [x] Écritures limitées à `studies/06_legacy_audit/` et `reports/step45C_*`.
