# tests/test_config.py
import pytest
from trading_system.core.config import load_config, ConfigError


def test_valid_backtest_config(tmp_path):

    config_content = """
project:
    name: td05

paths:
    data_root: data
    logs_root: logs

run:
    mode: backtest

logging:
    level: INFO
    console: false

backtest:
    start_date: "2020-01-01"
    end_date: "2023-01-01"
    initial_capital: 100000
    commission: 0.001
    """

    config_file = tmp_path / "config.yaml"
    config_file.write_text(config_content)

    config = load_config(str(config_file))

    assert config.project.name == "td05"
    assert config.backtest.initial_capital == 100000


def test_invalid_mode(tmp_path):

    config_content = """
project:
    name: td05

paths:
    data_root: data
    logs_root: logs

run:
    mode: invalid

logging:
    level: INFO
    console: false
"""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(config_content)

    with pytest.raises(ConfigError):
        load_config(str(config_file))






