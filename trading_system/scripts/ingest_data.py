# scripts/ingest_data.py
"""
Data Ingestion Script
---------------------

Stage 3: Minimal raw data ingestion.

Downloads 1h bars and persists raw Parquet files.

Usage
-----
python scripts/ingest_data.py \
    --source yahoo \
    --symbol MSFT \
    --timeframe 1h
"""

import argparse
from pathlib import Path

from trading_system.data.ingestion.yahoo import YahooDataSource
from trading_system.data.ingestion.ibkr  import IBKRDataSource
from trading_system.data.cleaning.sanitize import sanitize_dataset

BASE_RAW_DATA_PATH = Path("trading_system/data/datasets/raw")
BASE_CLEAN_DATA_PATH = Path("trading_system/data/datasets/clean")


def get_data_source(source: str, symbol: str, timeframe: str):
    """
    Factory for vendor selection.
    """

    if source == "yahoo":
        return YahooDataSource(symbol, timeframe)

        return IBKRDataSource(symbol, timeframe)
    else:
        raise ValueError(f"Unsupported data source: {source}")


def main(source: str, symbol: str, timeframe: str) -> None:
    """
    Execute ingestion process.

    Parameters
    ----------
    source : str
        Data vendor
    symbol : str
        Market symbol
    timeframe : str
        Timeframe string (must be 1h)
    """

    data_source = get_data_source(source, symbol, timeframe)

    df = data_source.fetch()

    # Vendor-isolated directories
    (BASE_RAW_DATA_PATH / source).mkdir(parents=True, exist_ok=True)
    raw_path = BASE_RAW_DATA_PATH / source / f"{symbol}_{timeframe}.parquet"

    # write raw dataset
    df.to_parquet(raw_path, index=False)

    #  Build clean data directory and file path
    (BASE_CLEAN_DATA_PATH / source).mkdir(parents=True, exist_ok=True) 
    clean_path = BASE_CLEAN_DATA_PATH / source / f"{symbol}_{timeframe}.parquet"

    # Sanitize raw dataset and write cleaned dataset to output path
    sanitize_dataset(
        input_path=raw_path,
        output_path=clean_path,
        timeframe=timeframe
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--source", required=True)
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--timeframe", required=True)

    args = parser.parse_args()

    main(
        source=args.source,
        symbol=args.symbol,
        timeframe=args.timeframe,
    )

