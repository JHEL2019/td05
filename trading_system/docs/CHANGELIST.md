# CHANGELIST.md — Pending Code Changes
# td05: Event-Driven 1h Swing Trading System

**Instructions for Claude Code.**
Apply these changes in order. Each change has a pass condition — verify it before moving to the next.
Do not modify anything outside the files listed. Do not restructure folders.
Read CONTEXT.md first for full project context.

---

## CHANGE 001 — Add `symbol` field to `Bar` dataclass

**File:** `trading_system/core/types.py`
**Type:** Bug fix
**Reason:** `Bar` is missing the `symbol` field. The backtest engine and tests reference `bar.symbol`, causing AttributeError at runtime.

**Find this block:**
```python
@dataclass
class Bar:
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
```

**Replace with:**
```python
@dataclass
class Bar:
    """
    Representation of a single OHLCV market data bar.

    Attributes
    ----------
    symbol : str
        Asset symbol this bar belongs to (e.g. 'MSFT', 'BTCUSDT').
    timestamp : datetime
        Timestamp associated with the bar (bar-close).
    open : Decimal
        Opening price of the bar.
    high : Decimal
        Highest price during the bar.
    low : Decimal
        Lowest price during the bar.
    close : Decimal
        Closing price of the bar.
    volume : Decimal
        Trading volume during the bar.
    """
    symbol: str
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
```

**Pass condition:**
```bash
python -c "
from trading_system.core.types import Bar
from datetime import datetime
from decimal import Decimal
b = Bar(symbol='MSFT', timestamp=datetime.utcnow(), open=Decimal('100'),
        high=Decimal('110'), low=Decimal('95'), close=Decimal('105'), volume=Decimal('10'))
print('PASS: bar.symbol =', b.symbol)
"
```

---

## CHANGE 002 — Fix `portfolio.update()` call in backtest engine

**File:** `trading_system/backtest/engine.py`
**Type:** Bug fix
**Reason:** `portfolio.update()` expects `List[Trade]` but the engine passes a single `Trade` object, causing a TypeError.

**Find this block inside `run()`:**
```python
for trade in trades:
    self.portfolio.update(trade)
```

**Replace with:**
```python
if trades:
    self.portfolio.update(trades)
```

**Pass condition:**
```bash
python -c "
from decimal import Decimal
from datetime import datetime
from trading_system.backtest.engine import BacktestEngine
from trading_system.execution.execution_base import ExecutionBase
from trading_system.portfolio.portfolio import Portfolio
from trading_system.core.types import Bar, TradeIntent, IntentType

def dummy_signal(bar):
    return TradeIntent(symbol=bar.symbol, intent=IntentType.ENTER,
                       quantity=Decimal('1'), price=bar.close)

engine = BacktestEngine(
    signals=[dummy_signal],
    execution=ExecutionBase(),
    portfolio=Portfolio(initial_capital=Decimal('10000'))
)
bar = Bar(symbol='BTC', timestamp=datetime.utcnow(), open=Decimal('100'),
          high=Decimal('110'), low=Decimal('95'), close=Decimal('105'), volume=Decimal('10'))
engine.process_bar(bar)
print('PASS: position =', engine.portfolio.positions)
"
```

---

## CHANGE 003 — Fix typo in `market_data.py`

**File:** `trading_system/market_data/market_data.py`
**Type:** Bug fix
**Reason:** `pd.Timestam()` is a typo and raises AttributeError at runtime.

**Find:**
```python
df = df[df["timestamp"] >= pd.Timestam(self.start)]
```

**Replace with:**
```python
df = df[df["timestamp"] >= pd.Timestamp(self.start)]
```

Also check for the same typo on the end date line and fix if present:
```python
# Find:
df = df[df["timestamp"] <= pd.Timestamp(self.end)]
# (This one may already be correct — verify and leave unchanged if so)
```

**Pass condition:**
```bash
python -c "
from trading_system.market_data.market_data import MarketData
print('PASS: MarketData imported without error')
"
```

---

## CHANGE 004 — Fix `volatility.py` (wrong signal registered)

**File:** `trading_system/signals/volatility.py`
**Type:** Bug fix
**Reason:** The file currently registers `momentum_breakout` instead of `volatility_regime` and `atr`. This means `volatility_regime` is missing from the registry and `momentum_breakout` is registered twice (causing a duplicate registration error).

**Replace the entire file contents with:**

```python
# trading_system/signals/volatility.py

"""
Volatility signals.

Volatility signals detect regimes of increasing or decreasing
price variability, and compute volatility-based metrics used
for position sizing and risk management.
"""

import pandas as pd
from .registry import register_signal


@register_signal("volatility_regime")
def volatility_regime(
    data: pd.DataFrame,
    window: int = 20
) -> pd.Series:
    """
    Volatility regime detection signal.

    Identifies whether the current market is in a high or low
    volatility regime based on rolling standard deviation of returns.

    Parameters
    ----------
    data : pd.DataFrame
        Market OHLCV data.
    window : int
        Rolling window for volatility estimation.

    Returns
    -------
    pd.Series
        Volatility signal.
        1 = high volatility regime.
        0 = low volatility regime.
    """
    returns = data["close"].pct_change()
    vol = returns.rolling(window).std()
    threshold = vol.median()

    signal = pd.Series(0, index=data.index)
    signal[vol > threshold] = 1

    return signal


@register_signal("atr")
def average_true_range(
    data: pd.DataFrame,
    window: int = 14
) -> pd.Series:
    """
    Average True Range (ATR).

    ATR measures market volatility based on the True Range
    concept introduced by Wilder. Commonly used for position
    sizing and stop-loss placement.

    Parameters
    ----------
    data : pd.DataFrame
        Market OHLCV data.
    window : int
        ATR lookback window.

    Returns
    -------
    pd.Series
        ATR values aligned with the market data index.
    """
    high = data["high"]
    low = data["low"]
    close = data["close"]
    prev_close = close.shift(1)

    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()

    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = true_range.rolling(window).mean()

    return atr
```

**Pass condition:**
```bash
python -c "
import trading_system.signals
from trading_system.signals.registry import list_signals
signals = list_signals()
assert 'volatility_regime' in signals, 'FAIL: volatility_regime not registered'
assert 'atr' in signals, 'FAIL: atr not registered'
assert 'momentum_breakout' in signals, 'FAIL: momentum_breakout missing'
print('PASS: registered signals =', list(signals.keys()))
"
```

---

## CHANGE 005 — Rename docs files from `.log` to `.md`

**Files:** `trading_system/docs/` folder
**Type:** Consistency fix
**Reason:** Files were created with `.log` extension inconsistent with the project's documentation conventions.

**Run these commands from the repo root:**
```bash
mv trading_system/docs/architecture.log trading_system/docs/architecture.md
mv trading_system/docs/research_notes.log trading_system/docs/research_notes.md
mv trading_system/docs/workflow.log trading_system/docs/workflow.md
```

**Pass condition:**
```bash
ls trading_system/docs/
# Should show .md files, no .log files
```

---

## CHANGE 006 — Add CONTEXT.md and CHANGELIST.md to docs folder

**Type:** Documentation
**Reason:** These files need to live in the project for persistent context across sessions.

Copy the two files provided separately into `trading_system/docs/`:
- `CONTEXT.md`
- `CHANGELIST.md`

**Pass condition:**
```bash
ls trading_system/docs/
# Should include: CONTEXT.md  CHANGELIST.md  architecture.md  research_notes.md  workflow.md
```

---

## CHANGE 007 — Add `strategies/strategy_loader.py` (New File — Stage 8)

**File:** `trading_system/strategies/strategy_loader.py`
**Type:** New feature — Stage 8
**Reason:** The strategy loader is the missing link between YAML strategy files and the backtest engine. It reads a strategy YAML, looks up signal functions from the registry, and returns an assembled callable strategy object.

**Create this new file:**

```python
# trading_system/strategies/strategy_loader.py

"""
Strategy Loader.

Reads a YAML strategy definition and assembles a callable strategy
object that the backtest engine can use directly.

This module is the bridge between human-readable strategy YAML files
and the Python backtest engine. No changes to Python code are needed
when adding or modifying strategies — only the YAML file changes.

Architecture Position
---------------------

config/strategies/*.yaml
         |
         v
   StrategyLoader
         |
         v
   Assembled strategy callable
         |
         v
   BacktestEngine

Strategy YAML Format
--------------------

See config/strategies/pullback_trend.yaml for a full example.

Key fields:
  entry.conditions  - list of {signal, params, required_value}
  entry.logic       - AND | OR
  exit.conditions   - list of {signal, params, required_value}
  exit.logic        - AND | OR
"""

from pathlib import Path
from typing import Callable, Dict, Any, Optional, List

import yaml
import pandas as pd

from trading_system.signals.registry import get_signal, compute_signal
from trading_system.core.types import TradeIntent, IntentType
from decimal import Decimal


class StrategyError(Exception):
    """Raised when a strategy definition is invalid."""
    pass


def load_strategy(path: str | Path) -> Dict[str, Any]:
    """
    Load and validate a strategy YAML file.

    Parameters
    ----------
    path : str or Path
        Path to the strategy YAML file.

    Returns
    -------
    dict
        Validated strategy definition.

    Raises
    ------
    StrategyError
        If the strategy definition is missing required fields.
    """
    path = Path(path)

    if not path.exists():
        raise StrategyError(f"Strategy file not found: {path}")

    with path.open("r") as f:
        strategy = yaml.safe_load(f)

    _validate_strategy(strategy)

    return strategy


def _validate_strategy(strategy: dict) -> None:
    """
    Validate strategy definition structure.

    Parameters
    ----------
    strategy : dict
        Raw strategy dictionary from YAML.

    Raises
    ------
    StrategyError
        If required fields are missing or invalid.
    """
    required = {"name", "version", "description", "timeframe", "entry", "exit"}

    for key in required:
        if key not in strategy:
            raise StrategyError(f"Strategy missing required field: '{key}'")

    for section in ("entry", "exit"):
        block = strategy[section]

        if "conditions" not in block:
            raise StrategyError(f"Strategy '{section}' missing 'conditions'")

        if "logic" not in block:
            raise StrategyError(f"Strategy '{section}' missing 'logic'")

        if block["logic"] not in ("AND", "OR"):
            raise StrategyError(f"Strategy '{section}.logic' must be AND or OR")

        for i, cond in enumerate(block["conditions"]):
            if "signal" not in cond:
                raise StrategyError(
                    f"Strategy '{section}.conditions[{i}]' missing 'signal'"
                )

            # Verify signal exists in registry
            try:
                get_signal(cond["signal"])
            except KeyError:
                raise StrategyError(
                    f"Signal '{cond['signal']}' not found in registry. "
                    f"Check signals/ folder and ensure signal is registered."
                )


def _evaluate_conditions(
    data: pd.DataFrame,
    conditions: List[dict],
    logic: str
) -> pd.Series:
    """
    Evaluate a list of signal conditions against market data.

    Parameters
    ----------
    data : pd.DataFrame
        OHLCV market data (may be a rolling window).
    conditions : list
        List of condition dicts from strategy YAML.
    logic : str
        AND or OR — how to combine multiple conditions.

    Returns
    -------
    pd.Series (bool)
        True where conditions are satisfied.
    """
    results = []

    for cond in conditions:
        signal_name = cond["signal"]
        params = cond.get("params", {})
        required_value = cond.get("required_value")

        # Skip conditions used for sizing only (required_value: null)
        if required_value is None:
            continue

        series = compute_signal(signal_name, data, **params)
        results.append(series == required_value)

    if not results:
        # No active conditions — never trigger
        return pd.Series(False, index=data.index)

    if logic == "AND":
        combined = results[0]
        for r in results[1:]:
            combined = combined & r
    else:  # OR
        combined = results[0]
        for r in results[1:]:
            combined = combined | r

    return combined


def build_strategy_function(strategy_def: dict) -> Callable:
    """
    Build a callable strategy function from a strategy definition.

    The returned function accepts an enriched DataFrame (OHLCV + signals)
    and returns a list of TradeIntent objects for the latest bar.

    Parameters
    ----------
    strategy_def : dict
        Validated strategy definition (from load_strategy).

    Returns
    -------
    Callable
        Strategy function: (data: DataFrame, symbol: str) -> List[TradeIntent]
    """
    entry_conditions = strategy_def["entry"]["conditions"]
    entry_logic = strategy_def["entry"]["logic"]
    exit_conditions = strategy_def["exit"]["conditions"]
    exit_logic = strategy_def["exit"]["logic"]

    def strategy_fn(data: pd.DataFrame, symbol: str) -> List[TradeIntent]:
        """
        Evaluate strategy for the latest bar.

        Parameters
        ----------
        data : pd.DataFrame
            Full OHLCV DataFrame up to and including the current bar.
        symbol : str
            Asset symbol being evaluated.

        Returns
        -------
        List[TradeIntent]
            Trading intents for the current bar.
        """
        if len(data) == 0:
            return []

        entry_signals = _evaluate_conditions(data, entry_conditions, entry_logic)
        exit_signals = _evaluate_conditions(data, exit_conditions, exit_logic)

        latest_idx = data.index[-1]
        current_price = Decimal(str(data["close"].iloc[-1]))

        intents = []

        if exit_signals.iloc[-1]:
            intents.append(TradeIntent(
                symbol=symbol,
                intent=IntentType.EXIT,
                quantity=Decimal("0"),   # Portfolio determines actual size
                price=current_price
            ))
        elif entry_signals.iloc[-1]:
            intents.append(TradeIntent(
                symbol=symbol,
                intent=IntentType.ENTER,
                quantity=Decimal("0"),   # Portfolio determines actual size
                price=current_price
            ))
        else:
            intents.append(TradeIntent(
                symbol=symbol,
                intent=IntentType.HOLD,
                quantity=Decimal("0"),
                price=current_price
            ))

        return intents

    return strategy_fn
```

**Pass condition:**
```bash
python -c "
from trading_system.strategies.strategy_loader import load_strategy, build_strategy_function
print('PASS: strategy_loader imported successfully')
"
```

---

## Verification — Run Full Test Suite

After all changes are applied:

```bash
pytest -v
```

Expected: all existing tests pass. The pipeline test may need updating to use the new `Bar` signature with `symbol` as first argument — update any test fixtures accordingly.

**Fix test fixtures if needed:**
```python
# Old (missing symbol):
Bar(timestamp=datetime.utcnow(), open=Decimal('100'), ...)

# New (symbol first):
Bar(symbol='BTC', timestamp=datetime.utcnow(), open=Decimal('100'), ...)
```

---

## After All Changes — Update Stage Status

Update `CONTEXT.md` Stage table:
- Stage 7: change from `🔧 IN PROGRESS` to `✅ DONE` (once tests pass)
- Stage 8: change from `⏳ PENDING` to `✅ DONE` (once strategy_loader tests pass)

---

*Last updated: April 2026*
