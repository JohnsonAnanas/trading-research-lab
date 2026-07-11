# Step 67 Part C — Volatility Data Quality Audit

_Audit read-only de VIX/VIX3M. **Aucun régime/signal/stratégie/backtest.**_

## Verdict global : **WARN** (acceptable) — term structure **READY**

2 séries → **0 PASS strict, 2 WARN, 0 FAIL**. `term_structure_ready = True`, `vix3m_available = True`.
WARN dû au caveat `known_at = fetch time` (non-PIT ; closes VIX finaux).

| série | source | statut | rows | min_date | max_date | max value | <=0 | dup | outliers>100 | fresh (j) |
|---|---|---|---|---|---|---|---|---|---|---|
| VIX | CBOE | WARN | 9202 | 1990-01-02 | 2026-06-08 | 82.69 | 0 | 0 | 0 | 1 |
| VIX3M | CBOE | WARN | 4205 | 2009-09-18 | 2026-06-08 | 72.98 | 0 | 0 | 0 | 1 |

Matrice : `step67_vol_quality_matrix.csv` ; détail : `step67_vol_quality.json`.

## Lecture

- **VIX** : historique complet **1990→2026** (max 82.69 = pic covid mars 2020). 0 valeur ≤ 0,
  0 dupe, 0 outlier > 100, frais 1 jour.
- **VIX3M** : depuis son inception **2009-09-18**, frais 1 jour.
- **Term structure exploitable** (chevauchement VIX/VIX3M 2009-09-18→2026) → `vix_term_structure_slope`
  calculable plus tard.
- Caveat : `known_at = fetch time` (non-PIT). Closes finaux ⇒ erreur PIT faible, caveat conservé.

## Confirmations

✅ no-fetch (lecture lake) · ✅ no-key · ✅ no-regime/signal/stratégie/backtest. data/lake +
registry gitignorés ; rapports métadonnées seules.
