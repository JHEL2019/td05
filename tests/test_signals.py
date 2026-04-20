# tests/test_signals.py

import pytest
import numpy as np
import pandas as pd
from trading_system.signals.registry import list_signals, compute_signal
from trading_system.signals.engine import apply_signals

# --- Sample Market Data Fixture ---
@pytest.fixture
def sample_data():
    data = pd.DataFrame({
        "open": [100, 102, 101, 103, 104],
        "high": [101, 103, 102, 104, 105],
        "low": [99, 101, 100, 102, 103],
        "close": [100, 102, 101, 103, 104],
        "volume": [10, 12, 11, 13, 14]
    }, index=pd.date_range("2023-01-01", periods=5, freq="h"))
    return data

# --- Test Registry ---
def test_registry_has_signals():
    signals = list_signals()
    assert "moving_average_trend" in signals
    assert "momentum_breakout" in signals
    assert "volatility_regime" in signals
    assert "atr" in signals


# --- Test Signal Function Output ---
def test_compute_signal_returns_series(sample_data):
    param_map = {
        "moving_average_trend": {"fast": 2, "slow": 3},
        "momentum_breakout": {"window": 2},
        "volatility_regime": {"window": 2},
        "atr": {"window": 2},
    }

    for name in list_signals().keys():

        params = param_map.get(name, {})

        series = compute_signal(name, sample_data, **params)

        assert isinstance(series, pd.Series)
        assert len(series) == len(sample_data)


# --- Test Signal Engine ---
def test_apply_signals_adds_columns(sample_data):
    signal_config = {
        "trend" : {"function": "moving_average_trend", "params":{"fast": 2, "slow": 2}},
        "momentum": {"function": "momentum_breakout", "params": {"window": 2}},
        "atr": {"function": "atr", "params": {"window": 2}},
    }

    df = apply_signals(sample_data, signal_config)

    for col in signal_config.keys():
        assert col in df.columns
        assert isinstance(df[col], pd.Series)
        assert len(df[col]) == len(sample_data)


# --- Test ATR Indicator ---
def test_atr_values():

    data = pd.DataFrame({
        "high":  [10, 11, 12, 13],
        "low":   [9,  10, 11, 12],
        "close": [9.5, 10.5, 11.5, 12.5],
        "open":  [9.4, 10.4, 11.4, 12.4],
        "volume":[100, 100, 100, 100]
    })

    atr = compute_signal("atr", data, window=2)

    # ---- manual true range calculation ----

    tr_expected = [
        1.0,   # first bar -> high-low
        1.5,   # max(1, |11-9.5|=1.5, |10-9.5|=0.5)
        1.5,   # max(1, |12-10.5|=1.5, |11-10.5|=0.5)
        1.5    # max(1, |13-11.5|=1.5, |12-11.5|=0.5)
    ]

    tr_expected =pd.Series(tr_expected)

    atr_expected = tr_expected.rolling(2).mean()

    assert np.allclose(
        atr.values,
        atr_expected.values,
        equal_nan=True
    )
