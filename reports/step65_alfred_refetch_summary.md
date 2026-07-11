# Step 65 — ALFRED Vintage Re-run (NOT executed: key not visible)

_Tentative de re-fetch des 7 séries ALFRED vintage (Step 64 les avait reportées manquantes).
**Aucun régime, aucun signal, aucune stratégie, aucun backtest, aucune clé affichée/committée.**_

## Preflight clé

```text
FRED_API_KEY=missing   (dans la session du builder)
```

`FRED_API_KEY` a bien été défini côté utilisateur, mais **n'est pas visible dans la session
d'exécution du builder** (l'état du shell ne persiste pas entre sessions — même cas que le token
Tiingo). La valeur **n'a pas** été partagée dans le chat (bon réflexe sécurité), donc le builder
**ne peut pas** l'injecter.

## Décision : ALFRED NON exécuté (honnête, pas de fallback)

Conformément à la règle, ALFRED n'a **pas** été lancé et **aucun fallback vers FRED latest** n'a
été fait (cela empoisonnerait la couche PIT). Les 7 séries restent **pending_key** :
WALCL, RRPONTSYD, WTREGEN, NFCI, BAMLH0A0HYM2, BAMLC0A0CM, T5YIE. Manifeste « non exécuté » :
`step65_alfred_refetch_manifest.json` (aucune clé, aucune donnée).

## Comment débloquer (Step 66)

Pour que le builder voie la clé dans **sa** session, au choix :
1. **`setx FRED_API_KEY "..."`** côté utilisateur **puis ouvrir une nouvelle session** du builder
   (les sessions existantes n'héritent pas du `setx`).
2. Lancer le builder **depuis le même shell** où `$env:FRED_API_KEY` est défini.

Une fois la clé visible (`FRED_API_KEY=set` au preflight) + GO, relancer :

```text
python tools/execute_macro_fetch_plan.py --plan reports/step63_macro_fetch_plan.json \
  --lake-root data/lake --registry data/registry.sqlite \
  --manifest reports/step65_alfred_refetch_manifest.json --allow-network --go
```

Le code ALFRED est **prêt et testé** (`fetch_alfred`/`parse_alfred_vintage_csv_text`, clé lue depuis
l'env au runtime, jamais loggée/committée, realtime_start/end préservés, known_at = vintage release).
Les 3 FRED se re-fetcheraient aussi (idempotent, snapshots stables) ; CBOE resterait skipped.
