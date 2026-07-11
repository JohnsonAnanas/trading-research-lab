"""Backtest readiness framework (Steps 121-130).

Pre-registration + dry-run scaffolding for the lab's first LIMITED backtest. This
package **never computes returns, PnL or Sharpe** — it only defines costs,
benchmarks, splits, the H09 specification, a theoretical-exposure abstraction, a
dry-run harness, and a preflight audit. The actual backtest is Step 131 and
requires an explicit GO. No execution, no broker, no signal.
"""
