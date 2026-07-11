# Legacy Module Inventory — Whale Trader

_DRAFT_V1 — 2026-06-08 (Step 45C). Inventaire **documentaire** de
`legacy/whale_trader/` (lecture seule, aucun code exécuté, aucun test lancé). Mesures :
~30 000 lignes de package Python (pur Python, **sans pandas/numpy**), ~14 000 lignes de
tests (48 fichiers), 116 rapports, 55 docs, ~10 DB SQLite. Détail des décisions dans
[`legacy_salvage_matrix.csv`](legacy_salvage_matrix.csv)._

## Vue d'ensemble du package

```
whale_trader/
  cli.py (4552)        config.py (119)   models.py (266)
  data/        market_data_adapter, mock_provider, optional_provider, sec_form4 (637), sec_13f
  storage/     database.py (973) + schéma SQLite inline
  backtest/    event_backtester, sweep_runner (518), confirmation, overlay_sweep, metrics, slippage, sweep_report
  experiments/ config (filter DSL), metrics (+verdict labels), post_filter, resimulate (486), report
  execution/   alpaca_client (paper-only guard), order_manager, paper_trader
  risk/        portfolio_guard, position_sizer, trailing_stop_manager
  scoring/     whale_score (327), signal_engine, form4_features, regime_filter   <- thèse whale
  monitoring/  logger (secret-mask), reports
  research/    22 modules (~18k l.) : macro_data, liquidity_data, opportunity_intel, regime_lab (2047),
               strategy_lab, strategy_costs, slow_multi_asset, factor_rotation, macro_overlay,
               volcut_refinement, core_long_history, daily_ops (1183), candidate_watch, drift_monitor,
               paper_track, paper_readiness, db_health, shadow_{daily,monitor,strategies,longtest,voltarget}
```

**Dépendances externes** (pyproject) : `click, pyyaml, python-dotenv, requests, pydantic,
python-dateutil`. **Notable : aucune lib data/science** (pas de pandas, numpy, pyarrow,
scipy). Tout est calculé en Python pur — viable pour ~30 symboles EOD, mais un frein
structurel pour les ambitions data du nouveau lab (options chains, gros panels).

---

## Zone par zone

### Core (`cli.py`, `config.py`, `models.py`)
- **Rôle** : entrée CLI Click (1 point d'entrée), chargement config (.env+yaml), types domaine.
- **État** : `cli.py` = **monolithe 4552 l.** mais handlers **fins** (délèguent aux classes
  domaine). `config.py` propre + **garde paper-only fort**. `models.py` = mix générique/whale.
- **Dépendances** : `cli` importe quasi tout le package ; `config` autonome ; `models` autonome.
- **Couplage** : `cli` = point de couplage central (ingest whale + score whale + backtest + exec).
  `models` couple WhaleEvent/WhaleScore (whale) vs Order/Position/TradeSignal (générique).
- **Tests** : indirects via pipeline_integration ; config via conftest.
- **Valeur** : pattern thin-handler + config loader + types exécution génériques.
- **Risques** : monolithe difficile à tester par morceau ; types whale enracinés partout.

### Data adapters (`data/`)
- **Rôle** : OHLCV (Alpaca), events whales mock, SEC Form 4 / 13F, providers optionnels (stubs).
- **État** : `market_data_adapter` robuste (provenance + cutoff 16 min anti-lookahead) ;
  `sec_form4_adapter` (637) = **parser EDGAR XML sérieux** (modes historical/live, sampling,
  ingest stats anti-troncature) ; `sec_13f` et `optional_provider` = stubs/minces.
- **Dépendances** : `requests`, EDGAR/Alpaca URLs, `models.WhaleEvent`.
- **Couplage** : fort aux **API sources** (Alpaca, EDGAR hardcodés) ; découplé de la thèse
  (produit des WhaleEvent génériques).
- **Tests** : excellents (form4 mapping/historical/empty-symbol, provenance, ingest controls, mock isolation).
- **Valeur** : OHLCV fetch+provenance = haute ; parser Form 4 = haute *si* on revisite l'insider (P3-P4).
- **Risques** : URLs/XML EDGAR fragiles ; feed Alpaca IEX (≈3-5 % du volume consolidé).

### Storage (`storage/database.py` + schéma)
- **Rôle** : couche SQLite, ~12 tables, run_id isolation, upserts idempotents, migrations, provenance.
- **État** : bien conçu (cursor context manager, bulk upsert, migrations PRAGMA).
- **Dépendances** : `sqlite3`, `models`.
- **Couplage** : schéma assume WhaleEvent + tables research (paper_*, macro_series_cache).
  Multi-DB par phase (fragmentation).
- **Tests** : bars_cache, backtest_trades persistence, run_id.
- **Valeur** : **patterns** (run_id, idempotent upsert, provenance, bulk) = haute ; schéma whale = faible.
- **Risques** : architecture mono-SQLite vs ambition parquet+catalogue du nouveau lab.

### Backtest (`backtest/`) — **le cœur le plus précieux**
- **Rôle** : moteur event-driven + sweep grid + confirmation overlays + métriques.
- **État** : **no-lookahead manifeste et prouvé** (`sweep_runner` : `usable = [d for d in dates
  if d < asof]`, entrée sur la **barre suivant** le filing ; `confirmation` : features `< asof`).
  Métriques (Sharpe/Sortino/CAGR/DD) correctes. `slippage.py` (13 l.) symétrique = trop simple.
- **Dépendances** : `MarketDataAdapter`, `WhaleScoreEngine` (couplage *configurable*), `models`.
- **Couplage** : génération de candidats via WhaleEvent (à découpler), sinon générique. **0 écriture DB hors backtest_trades**, aucun stepNN dans le schéma.
- **Tests** : sweep_runner, confirmation, overlay_sweep, backtest_trades_persistence, resimulate.
- **Valeur** : **très haute** — moteur no-lookahead réutilisable comme socle du nouveau lab.
- **Risques** : coût symétrique 5 bps (pas d'impact marché) ; sizing flat-equity (pas de compounding).

### Experiments (`experiments/`)
- **Rôle** : DSL de filtres, métriques+verdict labels (KILL/KEEP_ALPHA…), post-filter, resimulate (variantes d'entrée/sortie).
- **État** : propre, no-lookahead (resimulate entre sur la **barre suivante**, jamais la barre verte elle-même).
- **Couplage** : faible ; harnais générique de test de variantes.
- **Tests** : experiment_runner, resimulate, overlay.
- **Valeur** : haute (DSL filtres + harnais de variantes + pattern de verdict).
- **Risques** : verdict thresholds heuristiques à reparamétrer.

### Execution (`execution/`) — **garde-fous excellents**
- **Rôle** : client Alpaca (paper-only), order_manager (signal→ordre, market-hours), paper_trader (boucle).
- **État** : **forteresse paper-only** — `alpaca_client` crash si URL ≠ paper (l.50-54),
  `enable_live()` lève NotImplementedError, `config.py` SystemExit(2) si base_url non-paper (l.100-107),
  DRY_RUN par défaut. `paper_trader` a un correctif « imported position safety ».
- **Dépendances** : `requests`, `models`, `risk/*`, `scoring/signal_engine` (couplage à découpler).
- **Couplage** : `paper_trader` appelle le signal engine inline (research↔exec à durcir).
- **Tests** : alpaca_client_mock, imported_position_safety, sync_alpaca.
- **Valeur** : **très haute** pour les garde-fous ; le reste générique une fois le signal découplé.
- **Risques** : couplage Alpaca ; séparation research/exec à rendre structurelle.

### Risk (`risk/`)
- **Rôle** : portfolio_guard (kill switch, cooldown, caps expo/pertes), position_sizer (risk-based), trailing_stop (ATR, BE+1R, modes internal/native).
- **État** : générique, propre, bien testé. Aucune logique whale.
- **Valeur** : haute (réutilisable tel quel pour tout système de trading).
- **Risques** : faibles.

### Scoring (`scoring/`) — **la thèse abandonnée**
- **Rôle** : whale_score (0-100), signal_engine (orchestration+univers+régime), form4_features (10 features insider), regime_filter (SPY 200MA + VIX).
- **État** : `whale_score`/`form4_features` = **100 % thèse whale** (réfutée Phase 13/14).
  `signal_engine` contient un **filtre d'univers + market-context réutilisables**. `regime_filter`
  (37 l.) = concept SPY/VIX générique.
- **Tests** : scoring, form4_features (excellents mais valident le monde mort).
- **Valeur** : scoring whale = nulle ; univers/régime = utiles.
- **Risques** : réutiliser whale_score sans sources whale = scores à zéro (faux).

### Monitoring (`monitoring/`)
- **Rôle** : logger (**masquage de secrets** par regex), reports (rendu markdown).
- **État** : logger = infra propre orthogonale ; reports = squelette générique + colonnes whale.
- **Valeur** : logger = haute (à promouvoir en infra) ; reports = pattern de renderer configurable.

### Research (`research/`, 22 modules)
- **Données** : `macro_data` (FRED, 27 378 obs, point-in-time, no-fabrication), `liquidity_data`
  (net-liquidity WALCL−RRP), `opportunity_intel` (radar 14 thèses, sources MISSING honnêtes),
  `db_health`/`paper_readiness` (read-only). → **macro/liquidity = haute valeur** (FRED = donnée P1 du nouveau lab).
- **Labs (0 stratégie promue / 78)** : `strategy_costs` (**cost model + verdict gates réutilisables**),
  `regime_lab` (2047 : **feature engine régime + harnais period-metrics + gates** = infra or ;
  10+ stratégies mortes), `strategy_lab`/`slow_multi_asset`/`factor_rotation`/`macro_overlay`/
  `volcut_refinement`/`core_long_history` = corps de stratégies **morts** (REFERENCE) avec quelques utilitaires (forward-fill, grid harness, cut classification).
- **Ops/monitoring** : `paper_track` (**chaîne de validators + cap $100k + audit + jamais appelé par daily-ops**),
  `drift_monitor` (shadow vs actual), `shadow_*` (logging d'allocations sans capital), `daily_ops`
  (1183 : orchestrateur 8 sous-étapes + classifieur de décision), `candidate_watch`.
- **Couplage** : fort à QQQ/GLD/SHY et à `phase16_etf.db` ; seuils dupliqués (2 weekdays stale,
  0.10 exposure shift…) ; **aucune écriture des tables d'exécution** (séparation respectée).
- **Tests** : très étendus (daily_ops, paper_track, drift, shadow_*, macro_data, regime_lab…).
- **Valeur** : FRED ingestion, cost model, regime feature engine, garde-fous paper_track,
  shadow analytics (shadow_monitor pur no-lookahead) = **récupérables** ; stratégies = REFERENCE.

### Tests (`tests/`, 48 fichiers, ~14k l.)
- **Rôle** : couverture sérieuse (no-lookahead, métriques, guards, FRED, ingest, idempotence).
- **Couplage** : valident le **monde whale/QQQ/GLD** (green ≠ pertinent pour le nouveau lab).
- **Valeur** : **templates** pour les briques salvageables ; tests de stratégies mortes = morts.

### Non-code
- **Scripts/scheduler** : `run_daily*.bat/.sh`, `register_windows_scheduler.bat`, `setup_alpaca.*`
  → **à dropper** (source du dual-copy / MAX_PATH / tâche nocturne désactivée en 45A).
- **Config** : `config.yaml` (poids scoring whale, seuils risk) → REFERENCE (pattern « tout
  paramétrable sans code » = bon ; clés whale = mortes).
- **DB** : `whale_trader.db` (runtime 1 Mo), `phase16_etf` (15 Mo), `phase13/15/step72/74/prepaper`
  → **archive historique** (REFERENCE) ; 3 fichiers `.db` à 0 octet = placeholders droppables.
- **Reports (116) + docs (55)** : record de recherche → REFERENCE (pas le système de gestion futur).
- **`.venv`** : à reconstruire (le nouveau lab ajoutera pandas/pyarrow).

---

## Couverture de l'inventaire

| Zone | Modules audités | Méthode |
|---|---|---|
| data + storage | 6 | agent read-only + schéma |
| backtest + experiments | 12 | agent read-only (preuves no-lookahead citées) |
| execution + risk + config + models + cli | 8 + structure CLI | agent read-only + lectures directes |
| scoring + monitoring | 6 | agent read-only |
| research (data/labs/ops) | 22 | 3 agents read-only |
| tests / scripts / DB / reports / packaging | groupés | listing + lectures (pyproject, config.yaml, registry, closeout) |

**Total : 57 modules de code + 8 ensembles infra/non-code = 65 composants** classés dans la
matrice. Couverture estimée du code exécutable : ~100 % des modules du package.
