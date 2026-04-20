# tading_system/signals/volatility.py

"""
Volatility signals.

Valatility signals detect regimes of increasing
or decreasing price variability.
"""

import pandas as pd
from .registry import register_signal

@register_signal("volatility_regime")
def volatility_regime(
    data: pd.DataFrame,
    window: int = 20
) -> pd.Series:
    """
    Volatility detection regime.

    Parameters
    ----------
    data: pd.DataFrame
        Market OPHLCV data.

    window: int
        Rolling window for volatility erstimation.

    Returns
    -------
    pd.Series
        Volatility signal (1 = high volatility).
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
    Computer Average True Range (ATR).

    ATR measures market volatility based on
    the True Range concept introduced by Wilder.

    Parameters
    ----------
    data : pd.DataFrame
        Market OHLCV data.

    window : int
        ATR lookback window.

    Returns
    -------
    pd.Series
        ATR values aligned with market data index.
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
