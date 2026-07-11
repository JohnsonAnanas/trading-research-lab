# Daily Market Intelligence (read-only)

> ⚠️ **NOT A TRADING SIGNAL.** Regime thresholds are ILLUSTRATIVE and NOT calibrated. This is a read-only market-state observation — not a trading signal, not an allocation.

**As of:** 2026-06-08  ·  **Data quality:** ok

## Regime
- **Primary:** `growth_risk_on`  (confidence 0.5, severity low, transition_risk 0.0)
- **Secondary:** (none)

## Evidence (positive)
- risk appetite positive (HYG>TLT)
- SPY 63d return positive
- tech leading the market (breadth)

## What changed vs previous available day
- previous: 2026-06-05 → `growth_risk_on` (regime_changed=False)
- confidence Δ 0.0, transition_risk Δ 0.0

## Data freshness & caveats
- panel asof 2026-06-08, 33 features present, 0 required missing
- prices_fred_cboe: known_at = fetch time (non-PIT MVP, D+1 gate)
- alfred: PIT vintages
- credit_oas: PIT but short history (2023-06+)
- credit_proxy: HYG/TLT/SHY price-based context (non-PIT, not OAS)

## Active pre-registered watches (read-only, NO result yet)
- **H09** [ACTIVE_OOS_WATCH]: 3 episodes pending, 0 measurable; earliest forward-complete 2026-06-15 (~7 days); NO result yet

_This is a market-regime observation for research only — NOT a trading signal (is_trade_signal=False)._
