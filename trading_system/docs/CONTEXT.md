# CONTEXT.md — Claude Session Briefing
# td05: Event-Driven 1h Swing Trading System

**Drop this file at the start of any Claude session (here or in Claude Code).**
It replaces the need to re-explain the project. Treat it as the single source of truth.
Full documentation: `trading_system/docs/ARCHITECTURE.docx`

---

## Project Identity

| Item | Value |
|---|---|
| Project name | td05 |
| Package name | trading_system |
| Python version | 3.10+ |
| Virtual env | `.env/` (venv + pip) |
| Repo root | `td05/` |
| Package root | `td05/trading_system/` |
| Install | `pip install -e .` from repo root |
| Test runner | `pytest` from repo root |

---

## Architecture in One Paragraph

This is a deterministic, event-driven 1-hour swing trading system for equities and crypto.
Signals are pure stateless functions of OHLCV data. Strategies are defined in YAML files
that combine signals with AND/OR logic into entry/exit rules. The backtest engine iterates
bars sequentially and passes each bar through: signals → strategy → risk → execution →
portfolio. Backtesting and live trading share the same interfaces. All parameters come from
YAML config files. Market data is stored in Parquet (raw and clean, versioned by vendor).
Jupyter notebooks are for research only. Production logic lives in Python modules.

---

## Non-Negotiable Rules

1. **Signals are pure, stateless functions** — input: DataFrame, output: Series, no side effects
2. **Strategies do not size positions** — they emit TradeIntent (ENTER/EXIT/HOLD) only
3. **Risk and sizing are centralised** — in `risk/position_sizing.py`
4. **Backtest and live share interfaces** — no separate logic paths
5. **All parameters come from YAML** — no hardcoded values anywhere
6. **Notebooks never contain production logic** — import modules, don't define them
7. **Visualisation layer reads outputs only** — never drives logic
8. **Fail fast on bad config** — ConfigError at startup, never mid-run
9. **Do not restructure folders** — the folder structure is frozen
10. **Do not challenge architecture decisions** — work within them; flag if a constraint limits quality

---

## Frozen Folder Structure

```
td05/
├── config/
│   ├── base.yaml
│   ├── backtest.yaml
│   ├── live.yaml
│   └── strategies/           ← one YAML file per strategy
├── tests/
└── trading_system/
    ├── main.py
    ├── core/                 ← config.py, logging.py, exceptions.py, types.py
    ├── data/
    │   ├── ingestion/        ← base_source.py, yahoo.py, binance.py, ibkr.py
    │   ├── cleaning/         ← sanitize.py
    │   ├── storage/          ← duckdb_manager.py, queries/*.sql
    │   └── datasets/         ← raw/, clean/  (not tracked in git)
    ├── market_data/          ← market_data.py
    ├── signals/              ← registry.py, engine.py, trend.py, momentum.py, volatility.py
    ├── strategies/           ← base.py, strategy_loader.py  [NEW - pending]
    ├── backtest/             ← engine.py, metrics.py
    ├── risk/                 ← position_sizing.py, risk_limits.py
    ├── portfolio/            ← portfolio.py, trade.py
    ├── execution/            ← broker_base.py, execution_base.py, alpaca.py, ibkr.py
    ├── notebooks/            ← 01_data_validation, 02_signal_research, 03_strategy_analysis
    ├── scripts/              ← ingest_data.py, run_backtest.py, run_live.py
    ├── logs/
    └── docs/                 ← ARCHITECTURE.docx, CONTEXT.md, CHANGELIST.md
```

---

## Vocabulary

| Term | Definition |
|---|---|
| Signal | Pure function: OHLCV DataFrame → numeric Series |
| Strategy | YAML file: combines signals with AND/OR logic into entry/exit rules |
| Trade Intent | ENTER / EXIT / HOLD — a decision, not an order |
| Trade | Executed position with lifecycle, size, price, PnL |
| Bar | Single OHLCV data point (1h by default) |
| Backtest | Event-driven historical simulation, bar by bar |

---

## Current Development State

| Stage | Name | Status |
|---|---|---|
| 0 | Repo Skeleton | ✅ DONE |
| 1 | Configuration | ✅ DONE |
| 2 | Logging | ✅ DONE |
| 3 | Data Ingestion | ✅ DONE |
| 4 | Data Cleaning | ✅ DONE |
| 5 | Market Data Layer | ✅ DONE |
| 6 | Signal Engine | ✅ DONE |
| 6.5 | Visualisation | ⏳ PENDING |
| 7 | Backtest Engine | 🔧 IN PROGRESS — has bugs (see CHANGELIST.md) |
| 8 | Strategy Loader (YAML) | ⏳ PENDING |
| 9 | Risk & Sizing | ⏳ PENDING |
| 10 | Metrics | ⏳ PENDING |
| 11 | Live Execution | 🔮 FUTURE |

---

## Known Bugs — Must Fix Before Stage 7 Tests Pass

See `CHANGELIST.md` for precise fix instructions.

| # | File | Bug |
|---|---|---|
| 1 | `core/types.py` | `Bar` dataclass missing `symbol: str` field |
| 2 | `backtest/engine.py` | `portfolio.update(trade)` passes single Trade; should be list |
| 3 | `market_data/market_data.py` | Typo: `pd.Timestam()` → `pd.Timestamp()` |
| 4 | `signals/volatility.py` | Registers `momentum_breakout` instead of `volatility_regime` |
| 5 | `docs/` folder | Files have `.log` extension — should be `.md` |

---

## Strategy Design (Key Concept)

Strategies live in `config/strategies/*.yaml`. Each file is self-contained and human-readable.
The Python engine never needs to change to add or modify a strategy.

```yaml
name: Pullback Trend
version: 1
description: >
  Enter long when price pulls back to MA in uptrend. Exit on trend reversal.

timeframe: 1h
instruments: [MSFT, AAPL]

entry:
  direction: long
  conditions:
    - signal: moving_average_trend
      params: {fast: 20, slow: 50}
      required_value: 1
    - signal: momentum_breakout
      params: {window: 10}
      required_value: 0
  logic: AND

exit:
  conditions:
    - signal: moving_average_trend
      params: {fast: 20, slow: 50}
      required_value: -1
  logic: OR

risk:
  max_position_pct: 0.05
  stop_atr_multiple: 2.0
  take_profit_atr_multiple: 4.0
```

**Available signals:** `moving_average_trend`, `momentum_breakout`, `volatility_regime`, `atr`

---

## Scripts Quick Reference

```bash
# Ingest data
python trading_system/scripts/ingest_data.py --source yahoo --symbol MSFT --timeframe 1h

# Run backtest
python trading_system/scripts/run_backtest.py \
  --config config/backtest.yaml \
  --strategy config/strategies/pullback_trend.yaml

# Run tests
pytest
pytest tests/test_signals.py  # specific file
```

---

## Config Schema (backtest.yaml)

```yaml
project:
  name: td05
paths:
  data_root: trading_system/data/datasets
  logs_root: trading_system/logs
run:
  mode: backtest          # backtest | live
logging:
  level: INFO             # DEBUG | INFO | WARNING | ERROR | CRITICAL
  console: false
backtest:
  start_date: '2020-01-01'
  end_date:   '2023-01-01'
  initial_capital: 100000
  commission: 0.001
```

---

## What to Do Next (Priority Order)

1. Apply all fixes in `CHANGELIST.md` (bug fixes)
2. Build `strategies/strategy_loader.py` (reads YAML, wires signals, applies AND/OR)
3. Build visualisation in `notebooks/03_strategy_analysis.ipynb`
4. Complete Stage 7 tests
5. Stage 8: risk and position sizing

---

*Last updated: April 2026 | Maintained by JH*
