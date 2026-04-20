# /trading_system/signal/momentum.py

"""
Momentum signals.

Momentum signals detect price acceleration and
breakout behaviour in market data.
"""


import pandas as pd
from .registry import register_signal


@register_signal("momentum_breakout")
def momentum_breakout(
    data: pd.DataFrame,
    window: int = 20
) -> pd.Series:
    """
    Price breakout momentum signal

    Parameters
    ----------
    data: pd.DataFrame
        Market OHLCV data.

    window: int
        Lookback window.

    Returns
    -------
    pd.Series
        Momentum signal.
    """

    high_roll = data["high"].rolling(window).max()
    low_roll = data["low"].rolling(window).min()

    signal = pd.Series(0, index=data.index)

    signal[data["close"] > high_roll] = 1
    signal[data["close"] < low_roll] = -1

    return signal
