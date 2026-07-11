# Step 57 — First Tiingo Fetch Executor (GO + Token Required)

_Exécuteur du premier fetch réel Tiingo, **GO explicite** donné. Exécution conditionnée à la
présence de `TIINGO_API_TOKEN`, `--allow-network` et `--go`. **Aucun backtest, aucune stratégie,
aucun signal, aucun broker.**_

## GO acknowledged

GO Step 57 reçu. L'exécuteur reste **fail-closed** : il refuse **avant tout octet réseau** si
l'une des conditions manque (GO, réseau, token, policy).

## Re-run avec token (Step 57R, 2026-06-09) : SUCCÈS 8/8

Premier run (sans token dans la session builder) : **refusé avant tout réseau** (fail-closed),
0 donnée. Re-run avec `TIINGO_API_TOKEN` fourni (injecté inline, **jamais affiché/committé**) :

```text
TIINGO_API_TOKEN=set
all_succeeded : True   token_logged : False   EXIT=0
```

**8/8 réussis** (SPY, QQQ, GLD, SHY, TLT, DBC, RSP, HYG), **1616 lignes** chacun,
**2020-01-02 → 2026-06-08**. Snapshots `snap_tiingo_<hash16>` (un par instrument) +
companion `actions.jsonl` (divCash/splitFactor/adj* séparés). Manifeste vérifié **sans token**
(`token_present_in_manifest=false`, 0 occurrence de `Authorization`/valeur de token). Détail
machine : `step57_first_tiingo_fetch_manifest.json`.

## Commande lancée (a refusé proprement)

```text
python tools/execute_tiingo_fetch_plan.py \
  --plan reports/step56_tiingo_first_fetch_plan.json \
  --lake-root data/lake --registry data/registry.sqlite \
  --manifest reports/step57_first_tiingo_fetch_manifest.json \
  --allow-network --go
```

## Ce que Step 57 a livré (prêt à exécuter dès qu'un token est fourni)

- **`providers/tiingo_fetcher.py`** : `get_tiingo_token` (lit l'env **uniquement à l'appel**,
  jamais loggé), `fetch_tiingo_eod_json_text(symbol, start, end, *, allow_network=False,
  token=None, ...)` (refuse **avant** lecture du token si réseau interdit ; token envoyé en
  **header Authorization**, jamais dans l'URL), `sanitize_error_message` (redaction token).
  Lib réseau importée **dans la fonction gardée** uniquement (vérifié AST).
- **`tiingo_fetch_executor.py`** : `execute_tiingo_fetch_plan(...)` — garde-fous GO + réseau +
  provider==tiingo + source policy `usage=programmatic_fetch` + **token requis** AVANT réseau ;
  écrit `part.jsonl` + **`actions.jsonl`** (divCash/splitFactor/adj* séparés) par instrument ;
  upsert source + `dataset_snapshot` (metadata `action_count`/`corporate_action_count`) ;
  échec d'un symbole **continue** les autres ; succès global = 8/8.
- **`tools/execute_tiingo_fetch_plan.py`** : CLI ; **n'affiche jamais le token**.
- **Succès complet testé via fetcher monkeypatché** (8 JSONL, 8 snapshots, actions companion,
  manifeste sans token) — **sans aucun réseau réel**.

## Known_at caveat / Tiingo caveats

- `known_at_policy = fetch_time_as_known_at_mvp_non_pit` (non-PIT).
- non survivorship-free ; freemium/payant (vérifier couverture) ; **token secret** ; licence
  interdisant la redistribution.

## Garde-fous Git / données

- `data/lake/**` et `data/registry.sqlite` **gitignorés** (`/data/`, `*.sqlite`) → non committés.
- Manifeste **métadonnées seules** (aucune ligne OHLCV brute, aucun token) committé.
- Aucune donnée réelle obtenue → rien à committer. legacy intact ; aucun broker/scheduler ;
  aucune stratégie/backtest/signal.

## Suite : Step 58 = Data Quality Audit (FAIT) → verdict WARN acceptable

L'audit read-only des 8 datasets a tourné : **overall WARN** (8 WARN, 0 FAIL), WARN dû
uniquement aux gaps de jours fériés (calendrier de bourse non modélisé en v0). Cf
`step58_data_quality_audit_summary.md`. Données saines → Step 59 (features price_trend PIT)
envisageable.
