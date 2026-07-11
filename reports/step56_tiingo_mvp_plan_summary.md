# Step 56 — Tiingo MVP Fetch Plan (No Fetch)

_Préparer **Tiingo** comme route API MVP programmatique après le blocage Stooq (Step 54).
**Aucun appel API, aucun token lu, aucun import HTTP, aucune donnée.**_

## Pourquoi Tiingo est désormais la route MVP préférée

Stooq gratuit n'est plus accessible programmatiquement (anti-bot). Tiingo offre une **API REST
propre avec token**, des **dividendes/splits séparés** (`divCash` / `splitFactor`) permettant une
reconstruction honnête du total-return, et est déjà `approved_mvp` au catalogue 46D. Reclassé :
`programmatic_access=api_ok`, `acquisition_modes=("programmatic_fetch",)`.

## Token requis (secret, jamais committé)

`token_required=true`, `token_env_var=TIINGO_API_TOKEN`. Le token est fourni **à l'exécution**
via la variable d'environnement uniquement — jamais dans le plan, le code, les tests ou le repo.
`tiingo_eod_url(symbol, start, end)` n'inclut **pas** le token (les tests vérifient l'absence de
`os.environ`/`getenv` dans le module).

## Aucun fetch exécuté

Plan audité uniquement : `network_allowed=false`, `requires_explicit_go=true`. Le builder est
déterministe ; le JSON committé
([`step56_tiingo_first_fetch_plan.json`](step56_tiingo_first_fetch_plan.json)) correspond
exactement à la sortie du builder (vérifié en test).

## Instruments du plan

SPY, QQQ, GLD, SHY, TLT, DBC, RSP, HYG — 2020-01-01 → 2026-06-09, `tiingo_ohlcv_actions`, jsonl,
`known_at_policy=fetch_time_as_known_at_mvp_non_pit`.

## Parser offline

`tiingo_parser.parse_tiingo_eod_json_text(...)` parse une fixture **synthétique**
(`tests/fixtures/tiingo/spy_sample.json`, 5 lignes, non téléchargée) en `DailyOHLCVRaw` validés ;
`parse_tiingo_eod_actions(...)` expose `divCash`/`splitFactor`/adj* **séparément** (pas fondus
silencieusement dans le raw). Aucun token, aucun réseau.

## Caveats

NON survivorship-free ; freemium/payant (vérifier la couverture) ; **token secret** ; licence
interdisant la redistribution ; `known_at = fetch time` (non-PIT).

## Workflow GO futur (Step 57)

Damien fournit `TIINGO_API_TOKEN` (env, hors repo) + **GO explicite** → un exécuteur Tiingo (à
écrire) lira ce plan, activera le réseau en opt-in explicite, téléchargera/parsera/validera/
écrira (lake gitignoré) + enregistrera la lignée. **Aucune exécution sans GO + token.**

## Tests

Part 56 couverte (plan valide no-network, GO requis, token documenté non lu, parser synthétique
valide + actions préservées, policy accepte Tiingo en programmatic, JSON committé == builder).
Suite globale **387 OK, 7 skipped**.
