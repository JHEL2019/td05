# /trading_system/signals/trend.py

"""
Trend signals.

Trend signals identify persistent  directional movement
in price data. These signals are computed using vecorized
pandas operations and return a numeric series aligned with 
the input market data index.
"""

import pandas as pd
from .registry import register_signal


@register_signal("moving_average_trend")
def moving_average_trend(
    data: pd.DataFrame,
    fast: int = 20,
    slow: int = 50,
) -> pd.Series:
    """
    Moving average crossover trend signal.

    Parameters
    ----------
    data: pd.DataFrame
        Market data containing OHLCV columns.

    fast: int
        Fast moving average window.

    slow: int
        Slow moving average window.

    Returns
    -------
    pd.Series
        Signal values:
        1  = bullish
        -1 = bearish
        0  = neutral
    """

    fast_ma = data["close"].rolling(fast).mean()
    slow_ma = data["close"].rolling(slow).mean()

    signal = pd.Series(0, index=data.index)

    signal[fast_ma > slow_ma] = 1
    signal[fast_ma < slow_ma] = -1

    return signal


