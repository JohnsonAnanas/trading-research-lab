# Step 64 — Guarded Macro Fetch (Executed under GO)

_Premiers exécuteurs macro + premier fetch **public FRED/ALFRED** sous GO explicite. **Aucun
régime, aucun signal, aucune stratégie, aucun backtest, aucun broker, aucun token requis.**_

## GO acknowledged

GO Step 64 reçu (fetch macro **public FRED/ALFRED uniquement** ; CBOE non exécuté). L'exécuteur
reste fail-closed : refuse avant tout réseau si `go`/`allow_network` manquent.

## Commande exécutée

```text
python tools/execute_macro_fetch_plan.py \
  --plan reports/step63_macro_fetch_plan.json \
  --lake-root data/lake --registry data/registry.sqlite \
  --manifest reports/step64_macro_fetch_manifest.json \
  --allow-network --go
```

## Résultat : 3 FRED OK · 7 ALFRED manquants (sans clé) · 2 CBOE skipped

| catégorie | séries | statut |
|---|---|---|
| **FRED latest (réussis)** | DGS10, DGS2, SOFR | ✅ fetché |
| **ALFRED vintages (manquants)** | WALCL, RRPONTSYD, WTREGEN, NFCI, BAMLH0A0HYM2, BAMLC0A0CM, T5YIE | ❌ FRED_API_KEY absent → **reporté MISSING, AUCUN fallback FRED** |
| **CBOE (non exécuté)** | VIX, VIX3M | ⏭️ `planned_not_executed` (accès incertain) |

`all_succeeded = False` (attendu : ALFRED nécessite une clé). Manifeste :
`step64_macro_fetch_manifest.json`.

### Séries FRED obtenues (réelles)

| série | lignes | min_date | max_date | snapshot |
|---|---|---|---|---|
| DGS10 | 1608 | 2020-01-02 | 2026-06-05 | snap_fred_dgs10_a384a3bb1e15 |
| DGS2  | 1608 | 2020-01-02 | 2026-06-05 | snap_fred_dgs2_8db9cfcd1427 |
| SOFR  | 1605 | 2020-01-02 | 2026-06-05 | snap_fred_sofr_34593d5e7bb2 |

`known_at = fetch time` (FRED latest, **non-PIT**, caveat documenté). Coverage realtime/vintage :
**aucune** (FRED latest n'a pas de realtime range ; les vintages ALFRED restent à acquérir).

## ALFRED honnête : pas de fallback (PIT préservé)

Les 7 séries révisables (balance sheet, NFCI, OAS, breakevens) **n'ont pas été téléchargées** :
ALFRED vintages exigent `FRED_API_KEY` (absent). Conformément à la règle, **aucun fallback vers
FRED latest** (cela empoisonnerait la couche PIT). Elles sont **reportées MISSING**, pas
fabriquées. (Note : les 7 occurrences de « FRED_API_KEY » dans le manifeste = le **nom** de la
variable d'environnement dans les messages d'erreur, **aucune valeur secrète** — aucune clé
n'existe.)

## CBOE non exécuté

VIX/VIX3M = `planned_not_executed` (accès CBOE incertain, pas de contournement). À trancher en
Step 65+.

## PIT / vintage caveats

- FRED latest (DGS10/DGS2/SOFR) : `known_at = fetch time`, non-PIT (taux quasi-finaux ; vérifier
  révisions avant usage causal).
- ALFRED vintages : **non obtenus** → la couche PIT macro reste incomplète.

## Garde-fous Git / données

`data/lake/**` et `data/registry.sqlite` **gitignorés** (vérifié `git check-ignore`) → non
committés. Manifeste **métadonnées seules** (row_count/dates/snapshots ; aucune observation brute ;
aucune valeur de clé). `git status` ne montre que code/tests/docs/reports/manifest. legacy intact ;
aucun broker/scheduler ; aucune stratégie/backtest/signal.

## Tests

`python -m unittest discover -s tests` → **521 OK, 7 skipped** (505 → 521, +16 ; succès
FRED/ALFRED testé via fetcher monkeypatché, sans réseau). Import-boundary `src` exit 0,
`import_boundary_bad` exit 1.

## Recommandation — Step 65

- **Données macro qualité audit** sur les 3 séries FRED obtenues (missing values, dates
  dupliquées, fréquence, fraîcheur) — analogue Step 58.
- Pour débloquer les **vintages ALFRED** (HY OAS, net liquidity, NFCI, breakevens — précurseurs
  régime centraux) : Damien fournit `FRED_API_KEY` (gratuit, env, hors repo) + re-GO → relancer
  la même commande (le code ALFRED est prêt/testé), **sans jamais fallback**.
- Décider la source CBOE (VIX/VIX3M).
**Toujours aucun regime monitor** tant que la couche macro n'est pas obtenue + auditée.
