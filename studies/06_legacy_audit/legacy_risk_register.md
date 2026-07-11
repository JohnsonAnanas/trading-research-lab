# Legacy Risk Register

_DRAFT_V1 — 2026-06-08 (Step 45C). Risques techniques portés par le code legacy, vus
sous l'angle « qu'est-ce qui contaminerait le nouveau lab si on récupérait naïvement ? ».
Échelle : gravité & probabilité ∈ {faible, moyenne, élevée, critique}. Le tri est par
gravité × impact._

| # | Risque | Gravité | Probabilité | Impact sur le nouveau lab | Mitigation |
|---|---|---|---|---|---|
| R1 | **Absence de point-in-time généralisé** | Critique | Élevée | Seul `macro_data` (forward-fill) et le backtest (bars<asof) sont PIT. Aucune couche vintage/bitemporal : fundamentals/estimates/révisions FRED rapatriés naïvement = lookahead garanti. | Construire une couche PIT bitemporelle (`as_of`/`knowledge_time`) AVANT toute donnée non-prix. ALFRED vintages pour FRED. Cf [`new_lab_architecture_implications.md`](new_lab_architecture_implications.md). |
| R2 | **Thèse whale single-name invalidée mais enracinée** | Élevée | Élevée | `models.WhaleEvent`, `whale_score`, `form4_features`, `signal_engine`, `cli ingest/score` sont tissés autour d'une thèse réfutée (Phase 13/14). Récupérer le mauvais bloc réimporte la thèse morte. | DROP le cœur whale ; ne récupérer que les briques génériques (univers, market-context). Liste dans [`drop_list.md`](drop_list.md). |
| R3 | **Mélange research / execution** | Élevée | Moyenne | `paper_trader.run_once()` appelle le signal engine inline ; si un bug de recherche déclenche un ordre, exécution non vérifiée. La séparation tient aujourd'hui par discipline, pas par architecture. | Mur dur : la couche research n'importe AUCUN broker. Exécution derrière garde paper-only + GO humain. Garder la forteresse `alpaca_client`/`config`. |
| R4 | **Lookahead résiduel hors backtest** | Élevée | Moyenne | Le moteur backtest est no-lookahead prouvé, MAIS les features research (regime_lab, macro_overlay) dépendent d'un forward-fill correct ; toute nouvelle feature non auditée peut réintroduire du lookahead. | Imposer la checklist [`../03_research_protocol/backtest_standards.md`](../03_research_protocol/backtest_standards.md) ; tests no-lookahead obligatoires par feature. |
| R5 | **Couplage QQQ/GLD/phase16 dans toute la couche research** | Élevée | Élevée | `daily_ops`, `drift_monitor`, `paper_track`, `shadow_*`, `candidate_watch` hardcodent CORE_SYMBOLS=(SPY,QQQ,GLD,SHY) et `MANAGED_UNIVERSE={QQQ,GLD}`. Réutiliser = hériter de l'univers mort. | Extraire les **patterns** (validators, drift, alertes) ; paramétrer l'univers ; rebuild des specs. |
| R6 | **Tests verts qui valident l'ancien monde** | Élevée | Élevée | 816 tests passent mais valident la thèse whale/QQQ/GLD. « Vert » ≠ « pertinent ». Risque de fausse confiance si on récupère un module + ses tests sans les requalifier. | Traiter les tests des modules salvageables comme **templates** à requalifier ; jamais lancer pytest dans legacy (écrit des temp dirs). |
| R7 | **Pas de stack data (pur Python, sans pandas/numpy/pyarrow)** | Élevée | Élevée | Viable pour ~30 symboles EOD, mais bloquant pour les ambitions du nouveau lab (options chains, gros panels, surfaces de vol). Récupérer tel quel = plafond de verre. | Adopter pandas/polars + pyarrow dans le nouveau lab ; réécrire les calculs lourds ; garder la logique (formules) du legacy comme spec de référence. |
| R8 | **DB SQLite multiples + convention stepNN** | Moyenne | Élevée | ~10 `.db` par phase + 116 rapports `stepNN` = fragmentation, pas de registre d'expériences requêtable, données dupliquées, 2 copies du projet. | Catalogue unique + registre d'expériences (cf Q8 archi). DB legacy = archive read-only. Abandonner stepNN. |
| R9 | **Dépendance Alpaca (data ET exécution)** | Moyenne | Élevée | `market_data_adapter` et `alpaca_client` hardcodent Alpaca (URLs, feed IEX ≈3-5 % du volume consolidé). Le nouveau lab veut des providers PIT/survivorship-free. | Abstraire la donnée derrière une interface provider ; Alpaca = un adapter paper parmi d'autres, pas la fondation data. |
| R10 | **Data quality du backtest legacy** | Moyenne | Moyenne | Dividendes non intégrés, slippage 5 bps optimiste, univers Alpaca = survivants, fenêtre unique 2021-2026 bull-dominée (1 bear), historique limité au tier Alpaca (2020-07). | Ne PAS réutiliser les **résultats** legacy comme vérité ; réutiliser le **moteur** avec total-return + coûts réalistes + univers survivorship-free + OOS multi-régimes. |
| R11 | **Scripts scheduler (dual-copy / MAX_PATH)** | Moyenne | Faible | `run_daily*.bat`, `register_windows_scheduler.bat` ont produit le dual-copy `C:\WhaleTrader` + la tâche nocturne (désactivée en 45A). Réactiver = relancer le legacy. | DROP les scripts ; nouveau lab = entrypoint propre, pas de scheduler hérité. |
| R12 | **Obsession paper-track (culturelle)** | Moyenne | Moyenne | Tout le système gravite autour d'1 paper $1000 QQQ/GLD. Risque d'optimiser l'opérationnel d'une stratégie = bêta plutôt que de chercher un edge. | Garder le **garde-fou** paper-track ; abandonner l'**obsession** ; l'exécution est le dernier gate, pas le centre de gravité. |
| R13 | **Cost model proxy-only** | Faible | Moyenne | `strategy_costs`/`slippage` = bps × turnover, sans impact marché ni tick. Récupérable mais optimiste pour des actifs moins liquides. | Récupérer le cost model comme socle ; documenter ses limites ; ajouter impact/capacité quand on sort des ETF ultra-liquides. |
| R14 | **Modules utiles mais trop spécifiques** | Faible | Moyenne | Beaucoup de briques (shadow_strategies, candidate_watch, volcut) mêlent un bon pattern à des specs mortes. Risque de copier le tout « parce que ça marche ». | Extraire le pattern, jeter les specs. Règle : ne récupérer que ce qui est paramétrable et testé hors thèse whale. |
| R15 | **Rapports générés volumineux** | Faible | Moyenne | 116 reports + 55 docs ; utiles comme leçons mais lourds, format hétérogène (md/json/csv). | Distiller les leçons (déjà fait en partie dans `studies/05`) ; archive read-only ; renderer unique dans le nouveau lab. |

## Synthèse des risques

- **3 risques critiques/élevés structurants** : R1 (point-in-time), R2 (thèse whale enracinée),
  R3 (research↔execution) — ils dictent l'architecture du nouveau lab.
- **Le fil rouge** : le legacy est **techniquement sain mais épistémiquement daté** — son code
  est propre et testé, mais il valide et sert un monde (whale single-name, QQQ/GLD, 1 fenêtre
  bull) qu'on a décidé d'abandonner. Le danger n'est pas un bug ; c'est d'**hériter de la thèse
  par accident** en récupérant trop.
- **Règle de récupération** : ne salvager que ce qui est (a) générique, (b) testé, (c)
  séparable de la thèse whale et de l'univers QQQ/GLD/phase16. Tout le reste = REFERENCE ou DROP.
