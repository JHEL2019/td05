"""
test_market_data.py
===================

Unit tests for the MarketData event stream.

These tests verify that:

1. Parquet files are loaded correctly
2. Multiple symbols are combined
3. Events are sorted deterministically
4. Iterator produces correct events
"""

from pathlib import Path

import pandas as pd

from trading_system.market_data.market_data import MarketData


def create_test_dataset(tmp_path: Path):
    """
    Create a temporary parquet dataset for testing.
    """

    data_path = tmp_path / "clean" / "yahoo"
    data_path.mkdir(parents=True)

    df_aapl = pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01", periods=3, freq="1h"),
            "symbol": ["AAPL"] * 3,
            "open": [100, 101, 102],
            "high": [101, 102, 103],
            "low": [99, 100, 101],
            "close": [100.5, 101.5, 102.5],
            "volume": [1000, 1100, 1200],
            "timeframe": ["1h"] * 3,
            "source": ["yahoo"] * 3,
        }
    )

    df_msft = pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01", periods=3, freq="1h"),
            "symbol": ["MSFT"] * 3,
            "open": [200, 201, 202],
            "high": [201, 202, 203],
            "low": [199, 200, 201],
            "close": [200.5, 201.5, 202.5],
            "volume": [2000, 2100, 2200],
            "timeframe": ["1h"] * 3,
            "source": ["yahoo"] * 3,
        }
    )

    df_aapl.to_parquet(data_path / "AAPL_1h.parquet")
    df_msft.to_parquet(data_path / "MSFT_1h.parquet")

    return data_path

def test_market_data_load(tmp_path):
    """
    Test that MarketData loads parquet files correctly.
    """

    dataset_path = create_test_dataset(tmp_path)

    market = MarketData(
        data_path=dataset_path,
        timeframe="1h"
    )

    assert market.total_bars == 6


def test_market_data_iterator(tmp_path):
    """
    Test that Iterator produces events.
    """

    dataset_path = create_test_dataset(tmp_path)

    market = MarketData(
        data_path=dataset_path,
        timeframe="1h",
    )

    events = list(market)

    assert len(events) == 6
    assert "timestamp" in events[0]
    assert "symbol" in events[0]


def test_market_data_symbol_filter(tmp_path):
    """
    Test symbol filtering.
    """

    dataset_path = create_test_dataset(tmp_path)

    market = MarketData(
        data_path=dataset_path,
        symbols=["AAPL"],
        timeframe="1h",
    )

    events = list(market)

    assert len(events) == 3
    assert all(event["symbol"] == "AAPL" for event in events)


def test_market_data_sorted(tmp_path):
    """
    Ensure events are time ordered.
    """

    dataset_path = create_test_dataset(tmp_path)

    market = MarketData(
        data_path=dataset_path,
        timeframe="1h",
    )

    timestamps = [event["timestamp"] for event in market]

    assert timestamps == sorted(timestamps)
