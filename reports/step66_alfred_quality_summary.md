# Step 66 — ALFRED Vintage Quality Audit

_Audit **read-only**, vintage-aware, des 7 séries ALFRED obtenues. **Aucun régime, aucun signal,
aucune stratégie, aucun backtest, aucune clé.**_

## Verdict global : **WARN** (acceptable)

7 séries → **4 PASS, 3 WARN, 0 FAIL**. `no_fred_fallback_for_alfred = True`. Aucun FAIL → la
couche macro PIT est exploitable (sous caveats).

## Résultats par série

| série | statut | rows | obs range | realtime range | distinct vintages | dates multi-vintage | dup keys | missing |
|---|---|---|---|---|---|---|---|---|
| NFCI | PASS | 54113 | 2020-01-03..2026-05-29 | 2020-01-08..2026-06-03 | 333 | 334 | 0 | 0 |
| RRPONTSYD | PASS | 1611 | 2020-01-02..2026-06-08 | 2020-01-02..2026-06-08 | 1598 | 2 | 0 | 0 |
| T5YIE | PASS | 1611 | 2020-01-02..2026-06-08 | 2020-01-03..2026-06-08 | 1596 | 2 | 0 | 0 |
| WTREGEN | PASS | 642 | 2020-01-01..2026-06-03 | 2020-01-02..2026-06-04 | 335 | 306 | 0 | 0 |
| WALCL | WARN | 336 | 2020-01-01..2026-06-03 | 2020-01-02..2026-06-04 | 336 | 0 | 0 | 0 |
| BAMLH0A0HYM2 | WARN | 785 | 2023-06-09..2026-06-05 | 2023-06-09..2026-06-05 | 785 | 0 | 0 | 0 |
| BAMLC0A0CM | WARN | 784 | 2023-06-09..2026-06-05 | 2023-06-09..2026-06-05 | 783 | 0 | 0 | 0 |

Matrice : `step66_alfred_quality_matrix.csv` ; détail : `step66_alfred_quality.json`.

## Checks

row_count, obs min/max, realtime_start/end min/max, **dup (date, realtime_start) = 0 partout**,
**missing/non-numeric = 0 partout**, vintage coverage (distinct vintages + dates multi-vintage),
latest vintage freshness (0 j), realtime fields présents (oui), content_hash présent (registre),
**no_fred_fallback = True**.

## WARN (aucun FAIL)

- **WALCL** : 0 date multi-vintage (Fed balance sheet rarement révisé sur la fenêtre) — informatif.
- ⚠️ **BAMLH0A0HYM2 (HY OAS) & BAMLC0A0CM (IG OAS)** : historique **limité à ~3 ans**
  (2023-06-09→2026-06-05) et single-vintage. **Couverture insuffisante** pour un usage régime
  multi-cycle ; ces séries crédit sont des **précurseurs centraux** → à étendre/investiguer
  (Step 67+). Pas de donnée fabriquée.

## Lignée / PIT

`known_at = realtime_start` (vintage release) ; realtime_start/end préservés → couche **point-in-time
correcte** (contrairement aux FRED latest non-PIT du Step 64). `content_hash` présent par série.

## Confirmations

✅ no-fetch (lecture lake) · ✅ no-key · ✅ **no-fallback** · ✅ no-regime/signal/stratégie/backtest.
data/lake + registry gitignorés ; rapports métadonnées seules.

## Tests

`python -m unittest discover -s tests` → **544 OK, 7 skipped** (531 → 544, +13). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Recommandation — Step 67

Décider et obtenir la source **VIX/VIX3M** (CBOE public si accessible ; sinon FRED VIXCLS pour le
niveau VIX seulement + source alternative VIX3M), puis auditer la volatilité. Investiguer
l'historique court des **OAS crédit** (HY/IG) — extension ou source alternative. **Aucun regime
monitor** tant que la couche macro+vol n'est pas complète et auditée.
