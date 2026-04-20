# trading_system/market_data/market_data.py

"""
market_data.py
==============

Market data event stream for the event-driven backtesting system.

This module is responsible for loading historical market data stored in
Parquet files and providing a derterministic iterator over time-ordered
bars. The iterator acts as teh *time driver* for the backtesting engine.

Architecture Position
---------------------

clean parquet dataset

MarketData interator (THIS MODULE)

Backtest engine

signals -> strategy -> risk -> execution

Key Responsibilities
--------------------

1. Load clean market data from Parquet files
2. Apply symbol ad data filters
3. Ensure strict chronological ordering
4. Provide an event-driven iterator interface

Key Design Principles
---------------------

Deterministic:
    The same dataset msut alwys produe the same sequence of events.

Single Responsibility:
    THis module ONLY streams market bars. No signals or trading logic.

Event driven:
    Time progresses only when the iterator advances.

Dataset Assumptions
-------------------

Expected Parquet schema:

timestamp : datetime64
symbol    : str
open      : float
high      : float
low       : float
close     : float
volume    : float

Each row represents once 1-hour bar for the one symbol.

Example
-------

>>> market_data = MarketData(
...     data_path = "data/dataasets/clean/bars_1h.parquet",
...     symbols=["BTCUSDT"],
...     start="2022-01-01",
...     end="2023-01-01",
...     timeframe="1h",
...     source="yahoo"
... )

>>> for bar in market_data:
    print(bar)

Output:

{
    'timestamp': Timestamp('2022-01-01 01:00:00'),
    'symbol': 'BRTUSDT',
    'open': ...,
    'high': ...,
    'low': ...,
    'close': ...,
    'volume': ...,
    'timeframe': '1h',
    'source': 'yahoo'
}
"""

from pathlib import Path
from typing import Iterator, List, Optional, Dict, Any

import pandas as pd


class MarketData:
    """
    Event-driven market data iterator.

    This class loads histroical data from Parquet files and provides a
    deterministic stream of market bars. Each iteration returns a single
    bar event that represents one unit of time progression in the
    backtesting system.

    Parameters
    ----------
    data_path _ str or Path
        Path to teh Parquet dataset containing cleaned market data.

    symbol : list[str], optonal
        List of symbols to include in the stream.

    start : str or datetime, optional
        Start date of filter.

    end : str or datetime, optional
        End of date filter.

    Attributes
    ----------
    data : pandas.DataFrame
        Loaded and filtered dataset.

    pointer : int
        Current position in teh event stream.

    total_bars : int
        Total number of events available.
    """

    REQUIRED_COLUMNS ={
        "timestamp",
        "symbol",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "timeframe",
        "source",
    }

    def __init__(
        self,
        data_path: Path | str,
        symbols: Optional[List[str]] = None,
        start: Optional[str] = None,
        end: Optional[str] = None,
        timeframe: Optional[str] = None,
    ) -> None:

        self.data_path = Path(data_path)

        if not self.data_path.exists():
            raise FileNotFoundError(f"Market data file not found: {self.data_path}")

        self.symbols = symbols
        self.start = start
        self.end = end
        self.timeframe = timeframe

        self.data: pd.DataFrame = self._load_data()
        self.pointer: int = 0
        self.total_bars: int = len(self.data)


    def _load_data(self) -> pd.DataFrame:
        """
        Load and filter the Parquet dataset.

        Returns
        -------
        pandas.DataFrame
            Clean, filtered, and time-ordered market data.
        """

        files = sorted(self.data_path.glob("*.parquet"))

        if not files:
            raise ValueError(f"No parquet files found in {self.data_path}")

        frames: List[pd.DataFrame] = []

        for file in files:

            symbol = file.stem.split("_")[0]

            if self.symbols is not None and symbol not in self.symbols:
                continue

            df = pd.read_parquet(file)

            frames.append(df)

        if not frames:
            raise ValueError("No matching symbol data found")

        df = pd.concat(frames, ignore_index=True)

        # Validate schema
        missing = self.REQUIRED_COLUMNS - set(df.columns)

        if missing:
            raise ValueError(f"Dataset missing required columns:{missing}")

        df["timestamp"] = pd.to_datetime(df["timestamp"])

        # Timeframe filter
        if self.timeframe is not None and "timeframe" in df.columns:

            unique_tf = df["timeframe"].unique()

            if len(unique_tf) != 1 or unique_tf[0] != self.timeframe:
                raise ValueError(
                    f"Dataset timeframe mismatch. Expected {self.timeframe}, got {unique_tf}"
                )

        # Sort by timestamp, then by symbol
        df = df.sort_values(by=["timestamp", "symbol"], ignore_index=True)

        # Start date filter
        if self.start:
            df = df[df["timestamp"] >= pd.Timestam(self.start)]

        # End date filter
        if self.end:
            df = df[df["timestamp"] <= pd.Timestamp(self.end)]

        # Deterministic ordering
        df = df.reset_index(drop=True)

        return df


    def __iter__(self) -> Iterator[Dict[str, Any]]:
        """
        Iterator interface.

        Returns
        -------
        Iterator
            Stream of bar events.
        """
        return self


    def __next__(self) -> Dict[str, Any]:
        """
        Iterator interface.

        Returns
        -------
        dict
            Market bar event.

        Raises
        ------
        StopIteration
            When the dataset is exhausted.
        """

        if self.pointer >= self.total_bars:
            raise StopIteration

        row = self.data.iloc[self.pointer]
        self.pointer += 1

        return row.to_dict()


    def reset(self) -> None:
        """
        Reset the iterator to the beginning of the dataset.
        """
        self.pointer = 0


    def peek(self) -> Optional[Dict[str, Any]]:
        """
        View the next evernt without advancing the iterator.

        Returns
        -------
        dict or None
            Next bar event, or None it at end of stream.
        """

        if self.pointer >= self.total_bars:
            return None

        row = self.data.iloc[self.pointer]

        return row.to_dict()


    def remaining(self) -> int:
        """
        Number of remaining events.

        Returns
        -------
        int
        """

        return self.total_bars - self.pointer
