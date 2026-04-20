# data/ingestion/ibkr.py
"""
IBKR Data Source
----------------

Structured place holder for future implementation.

Real implementation will use IBKR API.
"""

from __future__ import annotations
import pandas as pd
from trading_system.data.ingestion.base_source import BaseDataSource


class IBKRDataSource(BaseDataSource):

    SOURCE_NAME = "ibkr"

    def fetch(self) -> pd.DataFrame:
        raise NotImplementedError(
            "IBKR ingestion not implemented in Stage 3"
        )
