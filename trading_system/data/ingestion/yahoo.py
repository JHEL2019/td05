# data/ingestion/yahoo.py
"""
Yahoo Finance 1h Data Source
----------------------------

Minimal raw market data downloader.

Responsibilities: 
- Download OHLCV bars
- Normalize scheme
- Enforce UTC timestamps
- Return pandas FataFrame (no side effects)

This module intentionally does NOT:
- Clean data
- Store data
- Modify schema based on config
"""

from __future__ import annotations

import pandas as pd
import yfinance as yf

from trading_system.data.ingestion.base_source import BaseDataSource


class YahooDataSource(BaseDataSource):
    """
    Minimal Yahoo Finance data source for 1h bars.

    Parameters : str
        Ticker symbol (e.g. MSFT)
    timeframe  : str
        TimeFrame string (must be '1h' for stage 3)
    """

    SOURCE_NAME = "yahoo"

    def fetch(self, period: str = "60d") -> pd.DataFrame:
        """
        Download market data  from Yahoo Finance .

        Parameters
        ----------
        period : str
            Yahoo period string (default 60d)

        Returns
        -------
        pd.DataFrame
            Normalized OHLCV dataset
        """

        if self.timeframe != "1h":
            raise ValueError("Yahoo source only support 1h in stage 3")

        df = yf.download(
            tickers=self.symbol,
            interval="1h",
            period=period,
            progress=False,
        )
        if df.empty:
            raise ValueError(f"No data returned for {self.symbol}")

        # flatten MultiIndex columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # move Datetime index into columns
        df = df.reset_index()

        # Lower case columns
        df.columns = df.columns.str.lower()

        # rename timestamp column
        df = df.rename(columns={"datetime":"timestamp"})

        # Force UTC
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

        df = df[
            ["timestamp", "open", "high", "low", "close", "volume"]
        ]

        df["symbol"] = self.symbol
        df["timeframe"] = self.timeframe
        df["source"] = self.SOURCE_NAME

        df = df.sort_values("timeframe").drop_duplicates("timestamp")

        return df



