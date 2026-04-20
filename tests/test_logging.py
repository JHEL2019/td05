import logging
from pathlib import Path

import pytest

from trading_system.core.logging import initialize_logging

EXPECTED_LOGGERS = {"system", "data", "trading"}

def test_initialize_logging_creates_loggers(tmp_path):
    """
    initialize _logging should return a dictionary
    containing the expected logger names.
    """

    loggers = initialize_logging(
        log_dir=tmp_path,
        level="INFO",
        console=False,
            )

    assert isinstance(loggers, dict)
    assert set(loggers.keys()) == EXPECTED_LOGGERS

    for name in EXPECTED_LOGGERS:
        assert isinstance(loggers[name], logging.Logger)


def test_log_files_are_created(tmp_path):
    """
    Logging a messege should create a corresponding log file.
    """

    loggers = initialize_logging(
        log_dir=tmp_path,
        level="INFO",
        console=False,
    )

    logger = loggers["data"]

    logger.debug("debug message")
    logger.info("info message")

    # --- ensure log handlers flush to disk ---
    for handler in logger.handlers:
        handler.flush()


    log_file = tmp_path / "data.log"
    contents = log_file.read_text()

    assert "info message" in contents
    assert "debug message" not in contents


def test_console_flag_does_not_raise(tmp_path):
    """
    Enabling console logging should not raise errors.
    """

    loggers = initialize_logging(
        log_dir=tmp_path,
        level="INFO",
        console=True,
    )

    loggers["system"].info("console test")


def test_no_duplicate_handlers_on_reinitialization(tmp_path):
    """
    Calling initialize_logging twice should not duplicate handlers.
    """

    loggers1 = initialize_logging(
        log_dir=tmp_path,
        level="INFO",
        console=False,
    )

    loggers2 = initialize_logging(
        log_dir=tmp_path,
        level="INFO",
        console=False,
    )

    logger = loggers2["system"]

    assert len(logger.handlers) == len(loggers1["system"].handlers)

