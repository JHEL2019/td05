# core/logging.py
"""
Logging infrastructure for the trading system.

This module provides a consistent logging setup across the project.
Each subsystem recevives its own logger writing to an individual file.

Loggers created:

    system  --> system.log
    data    --> data.log
    trading --> trading.log

All log files are written to the configured log directory.
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Dict

def _build_file_handler(log_path: Path, level: int) -> logging.Handler:
    """
    Building a rotating file handler.

    Parameters
    ----------
    log_path : Path
        Filee path of the log file.
    level : int
        Logging level (numeric).

    Returns
    -------
    logging.Handler
    """
    handler = RotatingFileHandler(
        filename = log_path,
        maxBytes = 5_000_000,
        backupCount = 5,
    )

    handler.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler.setFormatter(formatter)

    return handler


def _build_console_handler(level: int) -> logging.Handler:
    """
    Build a console logging handler.

    Parameters
    ----------
    level : int
        Logging level.

    Returns
    -------
    logging.Handler
    """

    handler = logging.StreamHandler()

    handler.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler.setFormatter(formatter)

    return handler


def create_logger(
    name: str,
    log_dir: Path,
    level: int = logging.INFO,
    console: bool = False,
    ) -> logging.Logger:
    """
    Create or retrieve a configured logger.

    Prevents duplicate handlers if the logger already exists.

    Parameters
    ----------
    name : str
        Loggere name.
    log_dir : Path
        Directory where log files are written.
    console : bool
        Whether to also log to console.

    Returns
    -------
    logging.Logger
    """

    logger=logging.getLogger(name)

    logger.setLevel(level)
    logger.propagate = False

    if logger.handlers:
        return logger   # prevent duplicate handlers

    log_dir.mkdir(parents=True, exist_ok=True)

    file_handler = _build_file_handler(log_dir / f"{name}.log", level)
    logger.addHandler(file_handler)

    if console:
        logger.addHandler(_build_console_handler(level))

    return logger


def initialize_logging(
    log_dir: Path,
    level: str,
    console: bool
) -> Dict[str, logging.Logger]:
    """
    Initialzoe_logging for the trading system

    Parameters:
    -----------
    log_dir : str or Path
        Directory where log files will be written.
    level : str
        Logging level as string
        Must be one of: DEBUG, INFO, WARNING, ERROR, CRITICAL
    console : bool
        If True, logs are also emitted to stdout.

    Returns:
    --------
    Dict[str, logging.Logger}
        Dictionary of initialized loggers.
    Keys:
        - "system
        - "data"
        - "trading"
    """
    # Normalize path
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Retrieve numeric value of level
    level = level.upper()
    if level not in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
        raise ValueError(f"Invalid logging level: {level}")
    numeric_level = getattr(logging, level)

    # Build loggers
    logger_names = ["system", "data", "trading"]
    loggers = {}

    for name in logger_names:
        logger = logging.getLogger(name)
        logger.handlers.clear()
        logger = create_logger(
            name=name,
            log_dir=log_path,
            level=numeric_level,
            console=console,
        )
        loggers[name]=logger

    return loggers 
