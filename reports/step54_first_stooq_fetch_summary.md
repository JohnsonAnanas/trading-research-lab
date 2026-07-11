# Step 54 — First Real Stooq Fetch (Executed under GO)

_Premier exécuteur de fetch réel, borné au plan audité Step 53, lancé **avec GO explicite de
Damien**. **Aucun backtest, aucune stratégie, aucun signal, aucun broker.**_

## GO acknowledged

GO Step 54 reçu (« fetch Stooq réel borné au plan Step 53 »). L'exécuteur reste **no-network par
défaut** : le réseau n'a été activé que pour ce run, via `--allow-network --go`.

## Commande exécutée

```text
python tools/execute_fetch_plan.py \
  --plan reports/step53_stooq_first_fetch_plan.json \
  --lake-root data/lake \
  --registry data/registry.sqlite \
  --manifest reports/step54_first_stooq_fetch_manifest.json \
  --allow-network --go
```

## Résultat : 0/8 — bloqué par un mur anti-bot Stooq ⚠️

| | |
|---|---|
| Instruments tentés | SPY, QQQ, GLD, SHY, TLT, DBC, RSP, HYG (8) |
| **Réussis** | **0** |
| **Échoués** | **8/8** |
| Snapshots registre | 0 |
| Lignes / dates / hashes | n/a (aucune donnée obtenue) |

**Cause racine (réelle, pas un artefact d'environnement) :** l'endpoint CSV gratuit de Stooq
(`https://stooq.com/q/d/l/?s=<sym>.us&i=d`) renvoie désormais, au lieu d'un CSV, une **page HTML
de vérification navigateur** (challenge **proof-of-work** JavaScript via `crypto.subtle` +
`/__verify`). Vérifié sur 3 variantes : endpoint daté, miroir `stooq.pl`, en-têtes navigateur
complets → **toutes** renvoient le même challenge (réponse 200, 796 octets de HTML, pas de CSV).
Le réseau **fonctionne** (réponses reçues) ; c'est Stooq qui **gate** l'accès. Un client stdlib
(`urllib.request`) ne peut pas franchir ce mur, et **ce serait identique sur la machine de
Damien** (ce n'est pas lié au sandbox).

**Décision :** je **n'implémente aucun contournement anti-bot** (résolution de PoW + cookie
`/__verify`) — fragile et hors périmètre. Résultat rapporté **fidèlement**.

## Ce que Step 54 a livré (et qui reste valable)

- **Exécuteur complet et testé** (`fetch_executor.py`, `providers/stooq_fetcher.py`,
  `tools/execute_fetch_plan.py`) : garde-fous GO + réseau **avant tout octet réseau**, source
  policy 46E, provider == stooq, validation OHLCV 46B (prix > 0, high/low cohérents,
  `known_at >= event_time`), écriture JSONL **par instrument** sous `lake_root`, upsert
  source + `dataset_snapshot` par instrument, `content_hash` par instrument, **manifeste
  métadonnées-only**, échec d'un symbole **n'interrompt pas** les autres.
- **No-network prouvé** : `fetch_stooq_csv_text(allow_network=False)` lève
  `NetworkNotAllowedError` ; la lib réseau est importée **dans la fonction gardée uniquement**
  (vérifié par AST) ; succès complet **testé via fetcher monkeypatché** (8 snapshots, manifeste
  8 instruments) **sans aucun réseau**.

## Known_at caveat / Stooq caveats

- `known_at_policy = fetch_time_as_known_at_mvp_non_pit` (non point-in-time).
- non survivorship-free ; ETF/liquides only ; pas de corporate actions ; pas de total-return ;
  ajustements Stooq opaques.

## Garde-fous Git / données

- `data/lake/**` et `data/registry.sqlite` sont **gitignorés** (`/data/`, `*.sqlite`) → **non
  committés**. `git status` ne montre que code/tests/docs/rapports + manifeste.
- Le manifeste (`step54_first_stooq_fetch_manifest.json`, **métadonnées seules, aucune ligne
  OHLCV brute**) est committé comme **trace d'audit** de la tentative.
- Aucune donnée réelle obtenue → rien à committer de toute façon.
- legacy intact ; aucun broker/Alpaca/scheduler ; aucune stratégie/backtest/signal.

## Recommandation — Step 55

L'endpoint Stooq gratuit n'est plus accessible programmatiquement (anti-bot). Deux voies
**sans contournement** :

1. **Drop manuel + register (recommandé, robuste)** : Damien télécharge les 8 CSV via son
   navigateur (qui résout le challenge), les dépose dans `data/lake/_inbox/`, puis un petit
   chemin `register_local_csv` réutilise l'**ingestion offline 46B/46E** (déjà testée) pour
   parser/valider/écrire/enregistrer. Zéro scraping, lignée propre.
2. **Pivot provider API** : utiliser **Tiingo** (REST + token, déjà `approved_mvp` au catalogue
   46D, dividendes/splits séparés) sous un **nouveau plan de fetch** (Step 53-bis) + GO. Implique
   un parser Tiingo (non implémenté) et une clé API.

Avant tout calcul de feature : **Step 55 = data quality audit** (complétude/gaps, dates
dupliquées, sanity prix, outliers de returns, couverture, caveat known_at) — **uniquement une
fois des données réellement obtenues** par l'une des voies ci-dessus.
