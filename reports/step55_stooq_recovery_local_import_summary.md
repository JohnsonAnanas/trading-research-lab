# Step 55 — Stooq Recovery + Local CSV Import

_Tirer proprement la leçon du Step 54 : Stooq programmatique bloqué par anti-bot → on **ne
contourne pas**, on ajoute un **import CSV manuel** propre et on reclasse Stooq. **Aucun fetch,
aucune donnée réelle committée, aucune DB committée.**_

## Diagnostic Step 54

L'endpoint CSV gratuit de Stooq renvoie une page de **challenge anti-bot JS (proof-of-work)** au
lieu d'un CSV → fetch programmatique **8/8 échec**. Le réseau fonctionne ; c'est Stooq qui gate.

## Pourquoi pas de contournement anti-bot

Résoudre le proof-of-work + dance de cookie `/__verify` serait **fragile** (casse au moindre
changement du JS) et relève du contournement de détection — **hors périmètre**. On refuse.

## Nouveau rôle de Stooq

`stooq_ohlcv_mvp` reclassé : `programmatic_access=blocked_antibot_as_of_step54`,
`acquisition_modes=("manual_csv_import",)`. La policy distingue maintenant :

| usage | Stooq | Tiingo | Yahoo/Alpaca |
|---|---|---|---|
| `primary_historical` (données déjà acquises, import manuel) | ✅ | ✅ | ❌ |
| `programmatic_fetch` (pull réseau) | ❌ (anti-bot) | ✅ | ❌ |

## Workflow d'import manuel

`data/lake/_inbox/` (gitignoré) reçoit les CSV déposés **manuellement** (navigateur). Puis
`inbox.build_import_requests_from_inbox(...)` → `local_import.import_local_stooq_csv(request)` :
valide le chemin (anti-traversal), valide la source policy (`primary_historical`), parse (parser
Stooq 46B), valide chaque barre, écrit JSONL + `source`/`dataset_snapshot` **uniquement** sous
les chemins explicites. `dry_run=True` n'écrit rien. Métadonnées :
`acquisition_method=manual_browser_download`, `stooq_programmatic_blocked=true`,
`survivorship_free=false`, `known_at = import time` (non-PIT). Cf
[`../docs/data/manual_csv_import.md`](../docs/data/manual_csv_import.md).

## Contrôles de sécurité

- **Anti-traversal** : `is_path_under` (realpath + commonpath) ; CSV hors inbox / `..` rejeté.
- Source policy : Stooq OK en `primary_historical`, **refusé** en `programmatic_fetch` ;
  Yahoo/Alpaca refusés ; provider doit correspondre.
- Validation OHLCV 46B (prix > 0, high/low cohérents, `known_at >= event_time`).
- **Aucun import réseau** (vérifié AST) ; `dry_run` n'écrit rien ; `/data/` gitignoré.

## Fichiers

Créés : `data/local_import.py`, `data/inbox.py`, `tests/test_local_csv_import.py`,
`tests/test_inbox_safety.py`, `docs/data/manual_csv_import.md`, ce rapport.
Modifiés : `data/sources.py` (champs `programmatic_access`/`acquisition_modes` + reclassement),
`data/source_policy.py` (usage `programmatic_fetch`), `docs/data/data_source_bootstrap.md`,
`docs/data/first_real_fetch_stooq.md`, `README.md`.

## Tests

Suite globale **387 OK, 7 skipped** (347 → 387, +40, Part 55 + Part 56). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Suite

Step 56 prépare **Tiingo** comme route API MVP (sans fetch). L'import manuel reste un
**secours/bootstrap ponctuel**, pas le pipeline principal.
