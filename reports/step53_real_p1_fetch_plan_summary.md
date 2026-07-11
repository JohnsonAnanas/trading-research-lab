# Step 53 — Real P1 Data Fetch Plan Summary

_Préparer le **premier fetch réel sans l'exécuter**. Le plan est un objet validé et auditable
(`reports/step53_stooq_first_fetch_plan.json`). **Aucun fetch, aucune donnée réelle, aucune
DB/parquet, aucune dépendance HTTP, aucun fichier écrit.**_

## Pourquoi pas de fetch encore

Rendre le premier téléchargement **auditable avant qu'il existe**. Le pipeline synthétique
(Step 49-52) a prouvé l'architecture ; on planifie maintenant le branchement réel sous garde-fous,
sans inventer l'architecture en chemin. Le réseau est **impossible par défaut** (no-network +
zéro import HTTP, vérifié par AST).

## Provider : Stooq (MVP)

`source_id = stooq_ohlcv_mvp` (approuvé *primary historical OHLCV* par la source policy 46E).
`provider = stooq`, `dataset_name = ohlcv_daily_raw`, `output_format = jsonl`, `frequency = daily`.

## Instruments (8, ETF/liquides)

`SPY, QQQ, GLD, SHY, TLT, DBC, RSP, HYG` — exactement les inputs prix du Market Regime Monitor v0.

## Plage de dates

`2020-01-01` → `2026-06-09`.

## Caveat known_at

`known_at_policy = fetch_time_as_known_at_mvp_non_pit` — **non point-in-time** (le `known_at`
sera l'heure du fetch, pas une politique clôture + délai de publication). À étiqueter clairement.

## Réseau désactivé

`network_allowed = False` sur le plan **et** la requête. `assert_no_network(plan)` passe.
Le module builder **n'importe aucune** lib réseau (`requests`/`urllib.request`/`http.client`).
`stooq_url_for_symbol` ne fait qu'**assembler une chaîne** (ex. `https://stooq.com/q/d/l/?s=spy.us&i=d`).

## GO requis

`requires_explicit_go = True`. **Aucune exécution sans GO explicite de Damien.**

## Checks de validation (à exécuter en Step 54)

- source policy : `stooq_ohlcv_mvp` approuvé comme OHLCV historique primaire ;
- assertion no-network (avant que le réseau soit activé explicitement) ;
- GO explicite requis ;
- chaque barre parsée valide (prix > 0, high/low cohérents, `known_at >= event_time`) ;
- `content_hash` déterministe ; dataset étiqueté `survivorship_free=false` ;
- écriture **uniquement** sous `lake_root` + `registry_path` explicites (tous deux gitignorés).

## Risques

- **non survivorship-free** (ETF/liquides only) ;
- **known_at = fetch time (MVP, non-PIT)** ;
- **ETF/liquides uniquement** ;
- **pas de corporate actions** pour l'instant ;
- **pas de total-return** pour l'instant ;
- ajustements Stooq opaques (cross-check Yahoo seulement si besoin).

## Forme exacte de la future commande Step 54 — ⚠️ NON EXÉCUTÉE

```text
# ⚠️ NE PAS LANCER EN STEP 53 — illustratif, sous GO Damien uniquement en Step 54
python -m trading_lab... fetch \
  --plan reports/step53_stooq_first_fetch_plan.json \
  --allow-network \                # opt-in EXPLICITE au moment du run (jamais dans le plan)
  --lake-root data/lake \
  --registry data/registry.sqlite \
  --go                             # confirme le GO humain explicite
# Effet attendu : 8 ETF Stooq -> parse -> validate -> JSONL sous data/lake + source/dataset_snapshot
# La donnée reste gitignorée ; seules les métadonnées entrent au registre.
```

## Tests / frontières

`python -m unittest discover -s tests` → **330 OK, 7 skipped** (302→330, +32). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1 (attendu).

## Prochain — Step 54

Premier **vrai** fetch Stooq, **uniquement si Damien dit GO explicitement** : exécuteur séparé,
flag réseau opt-in borné, réutilise l'ingestion 46B/46E, écrit data gitignorée + enregistre la
lignée.
