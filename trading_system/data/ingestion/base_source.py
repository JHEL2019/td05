# data/ingestion/base_source.py
"""
Base Data Source Interface
--------------------------

Defines the contract that all market data vendors must follow.

All data sources must:

- Return normalized OHLCV DataFrame
- Enforce UTC timestamps
- Match stict schema
- Be side-effect free
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import pandas as pd


class BaseDataSource(ABC):
    """
    Abstract base class for market data vendors.
    """

    def __init__(self, symbol: str, timeframe: str) -> None:
        self.symbol = symbol
        self.timeframe = timeframe

    @abstractmethod
    def fetch(self) -> pd.DataFrame:
        """
        Fetch normalized OHLCV data.

        Returns
        -------
        pd.DataFrame
            Must contain columns:
            timestamp, open, high, low, close, 
            volume, symbol, timeframe, source
        """
        pass
