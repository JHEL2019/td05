# data/cleaning/sanitize.py
"""
Data Sanitization Layer
=======================

This module transforms raw vendor datasets into validated, deterministic, reseach datat.

Purpose
-------
Raw vendor data frequently contains inconsitancies that can invalidate backtests and research: 

- dupliate bars
- missing timestamps
- invalid OHLV values
- timecone inconsistancies
 schema drift between vendors

This module performs strict validation and cleaning before data is allowd into the 
' datasets/clean' directory.

Pipeline Position
-----------------
datasets/raw   (immutable vendor data)

sanitize dataset()

datasets/clean   (validated reseach dataset)

Design Principles
----------------

Deterministic
    Given the same raw dataset, the cleaning result must be identical.

Vendor-agnostic
    Cleaning mus ust work for Yahoo, Binance, IBKR, etc.

Strict validation
    Bad dat should raise errors rather than silently corrupting research.

Output guarantees
-----------------

A clean dataset gurantees:

- uniform schema
- sorted timestamps
- no duplicates
- continuous time series
- valid OHLC relationship
- normalized UTC timezone
"""

from pathlib import Path
import pandas as pd

# -------------------------------------
# Expected Schema
# -------------------------------------

EXPECTED_SCHEMA = [
    "timestamp",
    "open",
    "high",
    "close",
    "volume"
]


# -------------------------------------
# Public Cleaning Entry Point
# -------------------------------------

def sanitize_dataset(
    input_path: Path,
    output_path: Path,
    timeframe: str = "1h"
) -> None:
    """
    Clean a raw dataset and write a vaildatd dataset.

    Parameters
    ----------
    input_path : Path
        Path to raw dataset Parquet file.

    output_path : Path
        Destination path for cleaned dataset.

    timeframe : str
        Expected bar interval (default: 1h)

    Raises
    ------
    ValueError
        If schema validation fails.

    RuntimeError
        If critical data errors are detected.
    """

    df = pd.read_parquet(input_path)

    validate_schema(df)

    df = normalize_timezone(df)

    df = shift_bar_to_close(df, timeframe)

    df = remove_duplicates(df)

    detect_missing_bars(df, timeframe)

    validate_OHLC(df)

    df = sort_dataset(df)

    write_clean_dataset(df, output_path)


# -------------------------------------
# Schema Validation
# -------------------------------------

def validate_schema(df: pd.DataFrame) -> None:
    """
    Ensure dataset matches expected market data scheme.
    """

    missing = set(EXPECTED_SCHEMA) - set(df.columns)

    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")


# -------------------------------------
# Timezome Normatlization
# -------------------------------------

def normalize_timezone(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize timestamps to UTC.

    All system components assume UTC timestamps.
    """

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

    return df



# -------------------------------------
# Shift Bar to Close
# -------------------------------------

def shift_bar_to_close(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """
    Convert start-of-bar timestamps to end-of-bar timestamps
    """

    delta = pd.Timedelta(timeframe)

    df["timestamp"] = df["timestamp"] + delta

    return df


# -------------------------------------
# Duplicate Detection
# -------------------------------------

def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Detect and remove duplicate tiemstamps.
    """

    duplicates = df["timestamp"].duplicated()

    if duplicates.any():
        df = df[~duplicates]

    return df


# -------------------------------------
# Missing Bar Detection
# -------------------------------------

def detect_missing_bars(
    df: pd.DataFrame,
    timeframe: str
) -> None:

    """
    Detect gaps in the time series.

    This checks that consecutive bars follow teh expected timeframe.
    It does NOT assume 24/7 trading, which allws equities data
    to contain overnight gaps.

    Parameters
    ----------
    df : pd.DataFrame
        Market dataset containing timestamp column.

    timeframe: str
        Expected interval (e.g. "1h")
    """

    df = df.sort_values("timestamp")

    expected_delta = pd.Timedelta(timeframe)

    deltas = df["timestamp"].diff().dropna()

    timestamps = df["timestamp"].iloc[1:]

    # same-day gaps only
    same_day = timestamps.dt.date == timestamps.shift(1).dt.date

    # find abnormal gaps   
    session_gaps = deltas[(deltas > expected_delta) & same_day]

    if not session_gaps.empty:
        raise RuntimeError(
            f"Detected {len(session_gaps)} missing bars within trading sessions."
        )


# -------------------------------------
# OHLC Sanity Checks
# -------------------------------------

def validate_OHLC(df: pd.DataFrame) -> None:
    """
    Validate OHLC price relationships.

    Rules
    -----

    high >= open
    high >= close
    high >= low

    low <= open
    low <= close
    """

    if (df["high"] < df["low"]).any():
        raise RuntimeError("Invalid OHLC: high < low detected")

    if (df["high"] < df["open"]).any():
        raise RuntimeError("Invalid OHLC: high < open detected")

    if (df["high"] < df["close"]).any():
        raise RuntimeError("Invalid OHLC: high < close detected")


    if (df["low"] > df["open"]).any():
        raise RuntimeError("Invalid OHLC: low > open detected")


    if (df["low"] > df["close"]).any():
        raise RuntimeError("Invalid OHLC: low > close detected")


# -------------------------------------
# Sort Dataset
# -------------------------------------

def sort_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sort dataset chronologically.
    """

    return df.sort_values("timestamp")


# -------------------------------------
# Write Clean Dataset
# -------------------------------------

def write_clean_dataset(
    df: pd.DataFrame,
    output_path: Path
) -> None:
    """
    Write cleaned dataset to Parquet.
    """

    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(
        output_path,
        index=False
    )
