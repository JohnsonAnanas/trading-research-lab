# Step 46B — Ingestion Readiness Checklist

_DRAFT_V1 — 2026-06-08. Conditions à satisfaire **avant le premier fetch** (Step 46B).
Tant qu'une case n'est pas cochée, on ne télécharge rien. 46B sera **dry-run / no-fetch par
défaut**._

## Conditions avant le premier fetch

- [ ] **Provider MVP choisi et configuré** (Stooq par défaut ; Tiingo si clé fournie) — sans
      clé, le mode reste **dry-run** (aucun appel réseau).
- [ ] **Statut survivorship explicite** : l'univers MVP est limité aux **ETF/indices/liquides**
      et chaque dataset est étiqueté `survivorship_free = false`.
- [ ] **Stratégie total-return figée** : reconstruction depuis raw + corporate_action, ou
      `adjustment_method = "provider_adjusted"` + caveat (cf design dédié).
- [ ] **`known_at` défini** pour chaque dataset (politique de disponibilité documentée).
- [ ] **Dossier data lake créé et gitignoré** (voir ci-dessous).
- [ ] **Couche provider abstraite** (interface) côté `data` — `research`/`execution` non concernés.

## Configuration attendue (46B)

- Clés API (Tiingo, etc.) lues depuis l'environnement / `.env` (gitignoré), **jamais**
  committées. Absence de clé ⇒ dry-run.
- Mode par défaut **`--dry-run` / no-fetch** ; le fetch réel est un flag explicite.
- Tout horodatage en **UTC** ; `ingest_time` et `content_hash` posés à l'ingestion.

## Dossier `data/lake` à créer plus tard (NON maintenant)

À matérialiser au Step 46B (et déjà couvert par `.gitignore` : `/data/`, `*.parquet`,
`*.db`, `*.sqlite`, `*.duckdb`) :

```
data/lake/
  raw/ohlcv/<provider>/<instrument>/ingest_date=.../part.parquet
  raw/corporate_actions/<provider>/...
  staged/ohlcv/ ...
  curated/total_return/asof=.../...
reference/instruments/ ...
```

> ⚠️ `/data/` est **ancré à la racine** dans `.gitignore` (fix Step 45F) : il ignore le lake
> mais **pas** le package source `src/trading_lab/data/`. Vérifier ce point avant de créer le
> lake.

## Comment ne pas committer de données

- Le lake (`/data/`, `/lake/`, `/artifacts/`) et tous les `*.parquet`/`*.db`/`*.sqlite`/
  `*.duckdb`/`.env` sont gitignorés.
- `git status` doit rester **propre** après une ingestion (aucune donnée suivie).
- Les **snapshots hashés** (parquet) ne sont jamais redistribués (licences providers).

## Enregistrement `source` + `dataset_snapshot` dans le registre (45F)

Chaque ingestion :
1. `RegistryStore.upsert_source(SourceRecord(...))` — provider, `point_in_time_support`,
   `revision_support`, `license`.
2. `RegistryStore.upsert_dataset_snapshot(DatasetSnapshotRecord(...))` — `content_hash`,
   `schema_version`, `known_at_policy`, `metadata` (statut survivorship, `adjustment_method`,
   univers, fenêtre).
3. Le registre local (`registry.sqlite`) reste **non committé** (reproductible depuis schema).

## Tests minimaux attendus pour 46B

- [ ] Le provider adapter **ne fait aucun appel réseau** en mode dry-run (test offline).
- [ ] Un fetch simulé (fixtures locales, **pas** de données marché réelles committées)
      produit un `daily_ohlcv_raw` conforme au contrat (colonnes + `known_at`).
- [ ] La reconstruction total-return passe les invariants no-lookahead (immunité aux actions
      `known_at > t`).
- [ ] `source` + `dataset_snapshot` sont bien écrits dans un registre **temporaire** de test.
- [ ] La frontière d'import reste verte (`data` ⊅ `research`/`execution`).
- [ ] Les tests 45E/45F restent verts ; `git status` propre.

## Go / No-Go pour 46B

**GO** dès que les conditions ci-dessus sont réunies, **et uniquement** pour :
construire la structure du lake (gitignorée), un **adapter provider MVP dry-run par défaut**,
et l'enregistrement `source`/`snapshot`. **NO-GO** pour : tout backtest, toute stratégie,
tout single-name survivorship-sensible sans provider payant.
