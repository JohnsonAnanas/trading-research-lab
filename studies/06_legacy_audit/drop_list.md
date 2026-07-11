# Drop List — what the new lab does NOT inherit

_DRAFT_V1 — 2026-06-08 (Step 45C). Ce qu'on abandonne explicitement. Pour chaque item :
**pourquoi on drop** et **ce qu'on garde comme leçon**. Dropper ≠ supprimer : le code
reste dans `legacy/` en lecture seule. On refuse juste d'en hériter._

---

## D1. La thèse whale single-name comme cœur du projet
- **Pourquoi** : empiriquement réfutée. Form 4-only : Phase 13 `th55_h30` train −19,98 % /
  test +0,93 % ; Phase 14 +short idem. 13F = T+45j périmé, longs only. Le single-name a été
  « enterré » dans le registry et le closeout.
- **Leçon gardée** : les signaux insiders/13F sont une **donnée de contexte** (P3-P4 du
  backlog), pas une source de vérité ni un cœur de projet. Le parser Form 4 reste en
  REFERENCE si on revisite l'insider un jour.

## D2. Les ~78 variantes de stratégies faibles
- **Pourquoi** : 7 familles, 78 stratégies testées, **0 promue** (registry : tout REJECTED ou
  WATCH_ONLY). SMA windows, dual-momentum, vol-cut grids, multi-asset, factor rotation, macro
  overlays, sector rotation — convergent vers « rien ne bat B » sur la fenêtre.
- **Leçon gardée** : les **mécaniques** (vol-targeting, trend filter, cost stress) et surtout
  l'infrastructure de test (cost model, regime features, gates) sont récupérables ; les
  **corps de stratégies** sont morts. Ne pas re-tester ces familles sur la même fenêtre.

## D3. Les anciennes DBs comme sources de vérité
- **Pourquoi** : ~10 SQLite par phase (whale-shaped, fenêtre Alpaca 2020-07+, dividendes non
  intégrés, univers = survivants). Les utiliser comme vérité = hériter de leurs biais.
- **Leçon gardée** : archive read-only utile pour relire l'historique. Le nouveau lab ingère
  des données **fraîches, point-in-time, survivorship-free** via sa propre couche data.

## D4. Les scripts scheduler
- **Pourquoi** : `run_daily*.bat/.sh`, `register_windows_scheduler.bat`, `setup_alpaca.*` ont
  produit le **dual-copy** `C:\WhaleTrader` + la **tâche nocturne** (désactivée en 45A,
  dernier run en échec 0x1). OS-specific, fragiles (MAX_PATH via `subst`).
- **Leçon gardée** : un workflow quotidien peut être utile, mais via un **entrypoint propre
  et idempotent**, jamais un scheduler hérité qui relance le legacy. La planification (si
  besoin) sera une décision explicite du nouveau lab.

## D5. L'obsession paper-track
- **Pourquoi** : tout le système gravite autour d'**un** paper $1000 QQQ/GLD. Optimiser
  l'opérationnel d'une stratégie qui est essentiellement du **bêta de-risqué** détourne de la
  vraie mission (chercher un edge compris).
- **Leçon gardée** : le **garde-fou** paper-track (whitelist, cap, audit, jamais auto-appelé)
  est excellent et conservé comme pattern. C'est l'**obsession**, pas le garde-fou, qu'on drop.

## D6. Les backtests opportunistes mono-fenêtre
- **Pourquoi** : la fenêtre 2021-2026 (1 seul bear, tier Alpaca) a servi de juge unique. Un
  edge validé sur une fenêtre bull-dominée n'est pas validé. Le legacy le savait (caveats
  honnêtes) mais a quand même testé 78 stratégies dessus.
- **Leçon gardée** : exiger OOS multi-régimes, walk-forward, et des données plus profondes
  avant tout verdict. La fenêtre unique est un **terrain d'apprentissage**, pas un tribunal.

## D7. La convention stepNN comme système de gestion de projet
- **Pourquoi** : 116 rapports + 55 docs `stepNN_*.md/json/csv` → prolifération non requêtable,
  2 copies, fichiers `.tmp`. Le « système de gestion » est devenu un tas de fichiers datés.
- **Leçon gardée** : la **traçabilité** est bonne ; il faut un **registre d'expériences**
  requêtable (id, hypothèse, données@version, params, résultats, gate) à la place de noms de
  fichiers. Cf [`../04_infrastructure_design/lab_architecture_questions.md`](../04_infrastructure_design/lab_architecture_questions.md) Q8.

## D8. Tout code qui mélange signal, backtest et exécution
- **Pourquoi** : `paper_trader` appelle le signal engine inline ; `cli.py` couple ingest +
  score + backtest + exec dans un monolithe. Mélanger ces couches = risque qu'une recherche
  déclenche un ordre, et code intestable par morceau.
- **Leçon gardée** : séparer durement les couches (cf [`new_lab_architecture_implications.md`](new_lab_architecture_implications.md)).
  La recherche n'importe aucun broker. L'exécution est un gate isolé.

## D9. Toute logique non point-in-time
- **Pourquoi** : sans PIT généralisé, toute donnée fondamentale/macro/estimée rapatriée
  produit du lookahead. Le legacy n'a du PIT que sur les prix (bars<asof) et un forward-fill
  macro — insuffisant pour fundamentals/estimates/révisions.
- **Leçon gardée** : le PIT est **la** décision d'architecture n°1 (R1 du risk register). Toute
  donnée entre dans le lab avec un `as_of`/`knowledge_time` ou n'entre pas.

---

## D10. La stack pur-Python (sans pandas/numpy) pour la donnée
- **Pourquoi** : élégant pour ~30 symboles EOD, mais plafond de verre pour options chains,
  gros panels, surfaces de vol. Récupérer les calculs pur-Python = se condamner à réécrire.
- **Leçon gardée** : les **formules** (vol-target Moreira-Muir, métriques, net-liquidity) sont
  une excellente spec de référence ; le nouveau lab les réimplémente sur pandas/polars + pyarrow.

## Ce qu'on NE drop PAS (rappel)
Pour éviter le sur-drop : on **garde** (SALVAGE/REFACTOR) le moteur backtest no-lookahead, les
garde-fous paper-only, l'ingestion FRED, le cost model, l'analytics shadow, les guards risque,
le logger secret-mask. Détail dans [`legacy_salvage_matrix.csv`](legacy_salvage_matrix.csv) et
[`refactor_candidates.md`](refactor_candidates.md).
