# Step 65 — FRED Macro Data Quality Audit (DGS10 / DGS2 / SOFR)

_Audit **read-only** des 3 séries FRED obtenues en Step 64. **Aucun régime, aucun signal, aucune
stratégie, aucun backtest, aucune clé.**_

## Verdict global : **WARN** (acceptable)

3 séries auditées → **0 PASS strict, 3 WARN, 0 FAIL**. WARN dû aux gaps de jours fériés + au
caveat known_at non-PIT (FRED latest). Aucune anomalie bloquante.

## Résultats par série

| série | statut | rows | min_date | max_date | dup | missing | gaps* | fresh (j) | content_hash |
|---|---|---|---|---|---|---|---|---|---|
| DGS10 | WARN | 1608 | 2020-01-02 | 2026-06-05 | 0 | 0 | 69 | 4 | true |
| DGS2  | WARN | 1608 | 2020-01-02 | 2026-06-05 | 0 | 0 | 69 | 4 | true |
| SOFR  | WARN | 1605 | 2020-01-02 | 2026-06-05 | 0 | 0 | 72 | 4 | true |

\* `gaps` = jours de semaine absents entre min/max (≈ jours fériés US sur 6,4 ans ; **attendu**).
Matrice : `step65_fred_macro_quality_matrix.csv` ; détail : `step65_fred_macro_quality.json`.

## Checks

row_count, min/max date, **dates dupliquées (0)**, **valeurs manquantes/non numériques (0)**,
gaps weekday approx (WARN, fériés), **fraîcheur 4 j** (max_date 2026-06-05 vs fetch 2026-06-09),
caveat known_at (non-PIT → WARN), content_hash présent (registre). Statuts PASS/WARN/FAIL.

## Caveat known_at

`known_at_policy = fred_latest_known_at_release_mvp_non_pit` — **non point-in-time** (FRED latest).
Taux quasi-finaux ; vérifier les révisions avant tout usage causal.

## Confirmations

✅ no-fetch (audit lit le lake local) · ✅ no-key · ✅ no-regime · ✅ no-signal · ✅ no-strategy ·
✅ no-backtest. Données saines (1608/1608/1605 lignes, 0 dupe, 0 missing).

## ALFRED

Voir `step65_alfred_refetch_summary.md` : **non exécuté** (FRED_API_KEY non visible dans la
session du builder) ; **aucun fallback FRED**.

## Recommandation — Step 66

Une fois `FRED_API_KEY` visible dans la session du builder + GO : relancer le fetch ALFRED
vintages (code prêt/testé), puis **audit qualité ALFRED** (coverage, realtime ranges, missing).
Décider la source CBOE VIX/VIX3M. **Aucun regime monitor** tant que la couche macro PIT (ALFRED)
n'est pas obtenue + auditée.
