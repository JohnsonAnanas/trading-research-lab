# Sector Breadth Features (Steps 89-91)

_Features de rotation/breadth sectorielle depuis les 11 ETF SPDR (+ SPY, DBC). **Read-only,
numbers only ; aucun régime/signal/stratégie/backtest/fetch.** N'importe pas le monitor._

## Où

- `features/sector_breadth.py` (Step 89) — `breadth_features_from_returns` (cœur pur) +
  `compute_sector_breadth_features` (latest).
- `features/sector_breadth_audit.py` (Step 90) — audit **indépendant** (recompute manuel).
- Intégré au panel historique (`historical_panel.py`, Step 91) — calcul **no-lookahead** par jour.

## Features

| feature | définition | catalogue |
|---|---|---|
| `sector_return_63d` (×11) | log-return 63j par ETF | supporting |
| `sector_dispersion_63d` | écart-type (pop) des 11 returns 63j | **catalogue** |
| `sector_breadth_positive_63d` | part des secteurs à return 63j > 0 | supporting |
| `cyclical_vs_defensive_63d` | moyenne(cycliques) − moyenne(défensifs) | supporting |
| `tech_vs_market_63d` | XLK return 63j − SPY return 63j | supporting |
| `energy_commodity_confirmation` | +1 si XLE&DBC>0, −1 si <0, 0 sinon | supporting |

Cycliques = XLK, XLY, XLC, XLF, XLI, XLE, XLB ; défensifs = XLP, XLU, XLV, XLRE (XLRE = sensible
aux taux, classé défensif). Mapping documenté.

## Injection dans le monitor (v3, Step 91)

- `broadening_cyclical` : branche signature **OU** breadth (cycliques > défensifs +0.03 ET
  >60 % secteurs positifs) — None-safe, n'affecte pas les scénarios synthétiques.
- `growth_risk_on` : support `tech_vs_market_63d > 0`.
- `inflation_commodity` : support `energy_commodity_confirmation > 0`.
- `recession` : support `cyclical_vs_defensive_63d < 0`.
- `sideways_choppy` (vrai range) : exige une dispersion sectorielle faible si disponible.

Effet : `no_clear_signal` **42 % → 27 %** sur 2020-2026, +2 épisodes plausibles (2022, AI 2023-24).

## Garde-fous

known_at = fetch time (non-PIT MVP, D+1 gate dans le panel). Audit indépendant (0 FAIL).
Artefacts JSONL **gitignorés** ; latest/matrices committés (agrégats). `is_trade_signal=false`.
