# Step 58 — Data Quality Audit (First Tiingo OHLCV Dataset)

_Audit **read-only** des 8 datasets OHLCV téléchargés via Tiingo (Step 57R). **Aucune feature,
aucun régime, aucun backtest, aucun signal.**_

## Verdict global : **WARN** (acceptable)

8 instruments audités → **0 PASS strict, 8 WARN, 0 FAIL**. Le WARN est dû **uniquement** aux gaps
de jours fériés (calendrier de bourse non modélisé en v0). Aucune anomalie bloquante. Dataset
**sain et exploitable** pour le Step 59 (features price_trend PIT).

## Résultats par instrument

| instrument | statut | rows | min_date | max_date | gaps* | OHLC viol. | vol<0 | vol=0 | outliers>20% | max\|ret\| | div | split |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tiingo:US:SPY | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 10.9% | 25 | 0 |
| tiingo:US:QQQ | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 12.0% | 26 | 0 |
| tiingo:US:GLD | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 10.3% | 0 | 0 |
| tiingo:US:SHY | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 1.0% | 77 | 0 |
| tiingo:US:TLT | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 7.5% | 77 | 0 |
| tiingo:US:DBC | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 7.9% | 4 | 0 |
| tiingo:US:RSP | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 12.0% | 25 | 0 |
| tiingo:US:HYG | WARN | 1616 | 2020-01-02 | 2026-06-08 | 62 | 0 | 0 | 0 | 0 | 6.5% | 77 | 0 |

\* `gaps` = jours de semaine absents entre min/max (≈ jours fériés sur 6,4 ans ; **attendu**).
Matrice machine : `step58_data_quality_matrix.csv` ; détail : `step58_data_quality_audit.json`.

## Principaux warnings (aucun FAIL)

- **~62 gaps de jours de semaine** par instrument = jours fériés US (NYSE ferme ~9-10 j/an ×
  ~6,4 ans). **Normal** : v0 ne modélise pas le calendrier de bourse (à raffiner plus tard).
- Aucun outlier de return > 20 % ; `max|ret|` plausible (QQQ 12 %, SPY 10,9 % = jours covid 2020).
- Dividendes cohérents : SPY/RSP ~25 (trimestriels), QQQ 26, SHY/TLT/HYG 77 (mensuels), DBC 4,
  **GLD 0** (ne distribue pas) ✓. **0 split** sur la période (correct).
- `content_hash` présent partout ; `known_at_policy = fetch_time_as_known_at_mvp_non_pit` (non-PIT,
  documenté).

## Sanity confirmée

- 1616 lignes par instrument (alignées) ; **0 date dupliquée** ; **0 violation OHLC** ;
  **0 volume négatif/nul**.
- known_at = fetch time (MVP, **non point-in-time**) — limitation connue, à corriger avec une
  vraie politique (clôture + délai) ou des vintages.

## Garde-fous

Lecture seule ; aucune écriture de données ; aucun réseau ; aucun token. Données + registre
restent **gitignorés** ; seules les métadonnées d'audit sont versionnées. Aucune stratégie,
aucun backtest, aucun signal.

## Recommandation — Step 59

Verdict WARN acceptable (gaps fériés seulement) → **OK pour features PIT minimales** :
calculer, depuis les données fetchées, les features `price_trend` (returns 63j + SMA200 +
price_above_sma) pour **SPY/QQQ** avec le caveat `known_at`, **sans** sortie de régime réelle,
**sans** stratégie/signal. Brancher les calculateurs Step 50 sur les `TimeSeriesPoint` construits
depuis le lake.
