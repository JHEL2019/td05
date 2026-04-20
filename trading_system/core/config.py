# config.py
"""
Configuration loader and valiator for the trading system.

Design Principles:
- Deterministic
- Explicit valiation
- No silence defaults
- Fail fast on invalid cofiguration
- Sturctured dataclass output (no loose dictionaries)
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from datetime import datetime
import yaml

# -----------------------------------------------
# Exceptions
# -----------------------------------------------

class ConfigError(Exception):
    """ Raised when configuration is invalid """
    pass

# ---------------------------
# Dataclasses (Structured Config Objects)
# ---------------------------

@dataclass(frozen=True)
class ProjectConfig:
    """ Project-level megtadata. """
    name: str


@dataclass(frozen=True)
class PathsConfig:
    """Filesystem paths used by the system"""
    data_root: Path
    logs_root: Path


@dataclass(frozen=True)
class RunConfig:
    """
    Runtime mode configuration

    mode:
        - "backtest"
        - "live"
    """
    mode: str           # 'backtest' or 'live'


@dataclass(frozen=True)
class LoggingConfig:
    """
    Logging configuration.

    level:
       DEBUG | INFO | WARNING | ERROR | CRITICAL

    console:
        Whether logs are printed to stdout.
    """
    level: str
    console: bool


@dataclass(frozen=True)
class BacktestConfig:
    """
    Backtest-specific configuration.

    start_date, end_date:
        ISO format date string: YYYY-MM-DD

    initial_capital:
        Must be > 0

    commission:
        Must be >= 0
    """
    start_date: str
    end_date: str
    initial_capital: float
    commission: float


@dataclass(frozen=True)
class Config:
    """
    Root configuration object returned by load_config().

    Structured and immutable.
    """
    project: ProjectConfig
    paths: PathsConfig
    run: RunConfig
    logging: LoggingConfig
    backtest: Optional[BacktestConfig] = None


# -----------------------
# Loaders
# -----------------------

def load_config(path: str) -> Config:
    """
    Load and validate YAML configuration file.

    Parameters
    ----------
    path: str
        Path to YAML config file.

    Returns
    -------
    Config
        Strutured configuration object.

    Raises
    ------
    ConfigError
        If valiation fails.
    """

    with open(path, "r") as f:
        raw = yaml.safe_load(f)

    _validate_config(raw)

    # Construct structured config object

    project = ProjectConfig(**raw["project"])

    paths = PathsConfig(
        data_root=Path(raw["paths"]["data_root"]),
        logs_root=Path(raw["paths"]["logs_root"])
    )

    run = RunConfig(**raw["run"])

    logging_cfg = LoggingConfig(**raw["logging"])

    backtest_cfg = None
    if run.mode == "backtest":
        backtest_cfg = BacktestConfig(**raw["backtest"])

    return Config(
        project=project,
        paths=paths,
        run=run,
        logging=logging_cfg,
        backtest=backtest_cfg,
    )


# -------------------------------------
# Load Strategies
# -------------------------------------
def load_strategies_config(path: str, strategy_name: str) -> Dict[str, Any]:
    """
    Load a strategy definition from strategies.yaml

    Returns
    -------
        Dict with keys: assets, timeframe, signals, weights, entry/exit thresholds.
    """
    with open(path) as f:
        raw = yaml.safe_load(f)

    if strategy_name not in raw:
        raise ConfigErro(f"Strategy '{strategy_name}' not found i {path}")

    return raw[strategy_name]



# -----------------------
# Validation Logic
# -----------------------

def _validate_config(cfg: dict) -> None:
    """
    Validate full configuration dictionsary,

    Performs:
        - Required section checks
        - Unknow key protetion
        - Type validation
        - Value validaton
    """

    if not isinstance(cfg, dict):
        raise ConfigError("Configuation must be a dictionary")

    allowed_top = {"project", "paths", "run", "logging", "backtest", "assets", "timeframe"}

    # Unknown top-level keys
    for key in cfg:
        if key not in allowed_top:
            raise ConfigError(f"Unknown top-level section: {key}")

    required_top = {"project", "paths", "run", "logging"}

    for key in required_top:
        if key not in cfg:
            raise ConfigError(f"Missing top-level section: {key}")


    _validate_project(cfg["project"])
    _validate_paths(cfg["paths"])
    _validate_run(cfg["run"])
    _validate_logging(cfg["logging"])

    if cfg["run"]["mode"] == "backtest":
        if "backtest" not in cfg:
            raise ConfigError("Missing 'backtest' sectio for backtest mode ")
        _validate_backtest(cfg["backtest"])

# -------------------------------------------------

def _validate_project(section:dict) -> None:
    allowed = {"name"}
    _reject_unknown_keys(section, allowed, "project")

    if "name" not in section:
        raise ConfigError("project.name is reqired")

    if not isinstance(section["name"], str):
        raise ConfigError("project.name must be a string")


def _validate_paths(section: dict) -> None:
    allowed = {"data_root", "logs_root"}
    _reject_unknown_keys(section, allowed, "paths")

    for key in allowed:
        if key not in section:
            raise ConfigError(f"paths.{key} is rquired")
        if not isinstance(section[key], str):
            raise COnfigError(f"path.{key} must be in string")


def _validate_run(section: dict) -> None:
    allowed = {"mode"}
    _reject_unknown_keys(section, allowed, "run")

    if "mode" not in section:
        raise COnfigError("run.mode is required")

    if section["mode"] not in {"backtest", "live"}:
        raise ConfigError("run.mode must be 'backtest' or 'live'")


def _validate_logging(section: dict) -> None:
    allowed = {"level", "console"}
    _reject_unknown_keys(section, allowed, "logging")

    if "level" not in section:
        raise ConfigError("logging.level is required")
    if "console" not in section:
        raise ConfigError("logging.console is required")

    if not isinstance(section["level"], str):
        raise ConfigError("logging.level must be a string")

    valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    if section["level"].upper() not in valid_levels:
        raise ConfigError(f"Invalid logging level: {section['level']}")

    if not isinstance(section["console"], bool):
        raise ConfigError("logging.console must be boolean")


def _validate_backtest(section: dict) -> None:
    allowed = {"start_date", "end_date", "initial_capital", "commission"}
    _reject_unknown_keys(section, allowed, "backtest")

    for key in allowed:
        if key not in allowed:
            raise ConfigError(f"backtest.{key} is required")

    try:
        datetime.fromisoformat(section["start_date"])
        datetime.fromisoformat(section["end_date"])
    except VallueError:
        raise ConfigError("start_date and end_date must be ISO formatted YYYY-MM-DD")

    if not isinstance(section["initial_capital"], (int, float)):
        raise ConfigError("inital capital must be numeric")
    if section["initial_capital"] <= 0:
        raise ConfigError("inital capital must be > 0")

    if not isinstance(section["commission"], (int, float)):
        raise ConfigError("commission must be numeric")
    if section["commission"] < 0:
        raise ConfigError("commission must be >= 0")


def _reject_unknown_keys(section: dict, allowed: set, name: str) -> None:
    """
    Reject any keys not explicitly allowed.
    Prevents silent schema drift.
    """
    for key in section:
        if key not in allowed:
            raise ConfigError(f"Unknown key in '{name}' section: {key}")


