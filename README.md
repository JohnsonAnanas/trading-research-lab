# Trading Research Lab

Trading Research Lab is a quantitative research workspace focused on market data quality, point-in-time features and disciplined hypothesis testing.

This is not a trading bot. The project is built around the parts that usually decide whether a strategy is real or an illusion: data provenance, no-lookahead rules, feature audits, falsification and careful backtest protocols.

## What it does

- Defines a research-first trading architecture.
- Builds market data and feature validation layers.
- Uses point-in-time and no-lookahead checks.
- Tracks hypotheses before running backtests.
- Keeps execution code isolated from research code.

## Stack

Python, Pandas, Polars, DuckDB, PyArrow, unittest, pytest.

## Status

Personal research lab. No live trading, no broker integration, no published signal.
