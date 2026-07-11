# Step 66 — ALFRED Vintage Re-run (Executed under GO + key)

_Re-fetch des 7 séries ALFRED vintage sous GO, `FRED_API_KEY` visible dans la session du builder.
**Aucun fallback FRED, aucune clé affichée/committée, aucun régime/signal/stratégie/backtest.**_

## Preflight clé

```text
FRED_API_KEY=set   (session du builder)
```
La valeur n'est **jamais** affichée/loggée/committée ; lue depuis l'env, ajoutée à l'URL **au
runtime** seulement (redaction des erreurs).

## Résultat : 7/7 ALFRED réussis

| série | rows | obs min..max | realtime_start min..max | vintages | dates multi-vintage |
|---|---|---|---|---|---|
| WALCL | 336 | 2020-01-01 .. 2026-06-03 | 2020-01-02 .. 2026-06-04 | 336 | 0 |
| RRPONTSYD | 1611 | 2020-01-02 .. 2026-06-08 | 2020-01-02 .. 2026-06-08 | 1598 | 2 |
| WTREGEN | 642 | 2020-01-01 .. 2026-06-03 | 2020-01-02 .. 2026-06-04 | 335 | 306 |
| NFCI | 54113 | 2020-01-03 .. 2026-05-29 | 2020-01-08 .. 2026-06-03 | 333 | 334 |
| BAMLH0A0HYM2 (HY OAS) | 785 | **2023-06-09** .. 2026-06-05 | 2023-06-09 .. 2026-06-05 | 785 | 0 |
| BAMLC0A0CM (IG OAS) | 784 | **2023-06-09** .. 2026-06-05 | 2023-06-09 .. 2026-06-05 | 783 | 0 |
| T5YIE | 1611 | 2020-01-02 .. 2026-06-08 | 2020-01-03 .. 2026-06-08 | 1596 | 2 |

`known_at = realtime_start` (date de vintage = PIT). realtime_start/realtime_end **préservés**.
Manifeste : `step66_alfred_refetch_manifest.json` (métadonnées seules, `key_present_in_manifest=false`,
`no_fred_fallback_for_alfred=true`).

## Couverture vintage / realtime

- NFCI : très révisée (54k lignes, 334 dates multi-vintage) — vintages riches ✓.
- WTREGEN : 306 dates multi-vintage ✓. RRPONTSYD/T5YIE : peu de révisions (2 dates multi).
- WALCL : 0 date multi-vintage (rarement révisé sur la fenêtre) — WARN informatif.
- ⚠️ **HY OAS / IG OAS (BAMLH0A0HYM2 / BAMLC0A0CM) ne remontent qu'à 2023-06-09 (~3 ans)** et
  sans multi-vintage. Couverture **limitée** (l'historique demandé partait de 2020-01-01).
  À investiguer Step 67+ (ces séries sont des **précurseurs crédit centraux** du regime monitor).

## Confirmations

✅ no-fetch hors GO · ✅ clé jamais affichée/committée · ✅ **AUCUN fallback FRED** (provider=alfred,
known_at=vintage) · ✅ no-regime/signal/stratégie/backtest. data/lake + registry **gitignorés**.

## Suite

Audit qualité ALFRED : `step66_alfred_quality_summary.md` (verdict WARN acceptable).
