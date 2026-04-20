# trading_system/signal/engine.py

"""
Signal engine.

This module applies configured signals to a market dataset.

Signals are defined in configuation files and dynamically
loaded from the signal registry. The engine executes each 
signal and appends the resulting series to the dataset.

Signals themselves remain pure functions and do not mutate
the dataset directly.
"""


import pandas as pd
from trading_system.signals.registry import compute_signal


def apply_signals(
    data: pd.DataFrame,
    signal_config: dict,
) -> pd.DataFrame:
    """
    Compute signals and attach them to the dataset.

    Parameters
    ----------
    data: pd.DataFrame
        Market OHLCV dataset.

    signal_config: dict
        Signal configuration loaded from YAML.

    Returns
    -------
    pd.DataFrame
        Dataset enriched with signal columns.
    """

    result = data.copy()

    for signal_name, cfg in signal_config.items():

        function_name = cfg["function"]

        params = cfg.get("params", {})

        series = compute_signal(function_name, data, **params)

        result[signal_name] = series

    return  result
