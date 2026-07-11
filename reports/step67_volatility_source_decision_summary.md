# Step 67 Part A — Volatility Source Decision

**Décision** : **CBOE public** (`cdn.cboe.com` daily-history CSV) = source **primaire** pour
**VIX** et **VIX3M** (seul accès public simple couvrant VIX3M). **FRED VIXCLS** = fallback
**niveau VIX uniquement** ; **aucun fallback VIX3M** (jamais fabriqué). Yahoo = cross-check
seulement ; payant rejeté pour le MVP.

CBOE vérifié **accessible sans contournement** (CSV propre, pas de challenge anti-bot). Caveat
`known_at = fetch time` (MVP non-PIT ; closes VIX finaux).

Détail : [`../docs/data/volatility_source_decision.md`](../docs/data/volatility_source_decision.md) ;
matrice : `step67_volatility_source_matrix.csv`.
