# scripts/run_backtests.py

"""
Backtest Runner

This script executes a batest using:

This script rumns a 1h swing trading backtest using:
- Backtest configuration (--config backtest.yaml)
- Strategy definition (--strategy_file strategies.yaml)
- Signals from the signal registry.
- Historical bar data

The scipt performs the following high-level steps:

1. Parse CLI arguments
2. Load system configuration
3. Load selected strategy definition
4. Retrieve historical market data.
5. Initialize portfolio and exection simulator
6. Run the backtest engine
7. OUtput summary results

Usage
-----
python3 trading_system/scrips/run_backtest.py \
                        --config config/backtest.yaml \
                        --strategy_file config/strategies.yaml \
                        --strategy_name basic_trend_strategy
"""
import argparse
import sys
from pathlib import Path
from decimal import Decimal
from functools import partial
import yaml

from trading_system.core.config import load_config, load_strategy_config, ConfigError
from trading_system.core.logging import initialize_logging
from trading_system.signals.registry import get_signal, list_signals
from trading_system.backtest.engine import BacktestEngine
from trading_system.portfolio.portfolio import Portfolio
from trading_system.execution.execution_base import ExecutionBase
from trading_system.core.types import Bar
from trading_system.data import load_bars

# -------------------------------------
# CLI Argument Parsing
# -------------------------------------

def parse_args() -> argparse.Namespace:
    """
    Parse command line arguments for backtesting.

    Returns
    -------
    argparse.Namespace
        Parsed CLI arguments containing:

        config  : str
            Path to bakctest configuration file

        strategy_file : str
            Path to strategy definition file

        strategy_name : str
            Name of strategy to be executed
    """
    parser = argparse.ArgumentParser(
        description="Run a backtest using YAML configuration files."
    )

    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to backtest.yaml configuration file"
    )

    parser.add_argument(
        "--strategy_file",
        type=str,
        required=True,
        help="Path to strategies.yaml file"
    )

    parser.add_argument(
        "--strategy_name",
        type=str,
        required=True,
        help="Strategy name inside strategies.yaml"
        )

    return parser.parse_args()


# -------------------------------------
# Strategy loader
# -------------------------------------

def load_strategy(strategy_file: str, strategy_name: str):
    """
    Load strategy definition and construct signal function.

    The strategy YAML defines signals declariatively. This function
    resolves them into callabnle funcions by retrieving them from
    the signal registry.

    Parameters
    ----------
    strategies_file : str
        Path to the strategies.yaml

    strategy_name : str
        Strategy name inside the YAML file

    Returns
    -------
    tuple
        signal_functions : list
            List of callable signals functions

    strategy_cfg : dict
       raw strategy configuration dictionary
    """

    strategy_cfg = load_strategy_config(strategy_file, strategy_name)

    signal_functions = []

    signals = srategy_cfg.get("signals", {})

    for signal_name, signal_cfg in signals.item()

        function_name = signal_cfg["function"]
        params = signal_cfg.get("params", {})

        # Retrieve signal from registry
        try:
            fn = get_signal(function_name)
        except KeyError:
            raise ValueError(f"Signal '{signal_name}' not found in signal registry")

        # Use partial to bind parameters 
        fn_wrapped = partial(fn, **params)
        signal_functions.append(fn_wrapped)

    return signal_functions, strateg_cfg


# -------------------------------------
# Main Backtest Entry Point
# -------------------------------------

def main() -> None:
    """
    Execute backtest using provided configuration.

    Workflow
    --------

    1. Parse CLI arguments
    2. Load configuration
    3. Initialize logging
    4. Load Strategy
    5. Load historical bar data
    6. INitialize portfolio and execution engine
    7. Run backtest engine
    """

    args = parse_args()

    # --------------------------------------
    # Load configuration
    # --------------------------------------

    try:
        config = load_config(args.config)
    except ConfigError as exc:
        print(f"[CONFIG ERROR] {exc}")
        sys.exit(1)

    # -------------------------------------
    # Initialize logging
    # -------------------------------------

    initialize_logging(
        log_dir=config.paths.logs_root,
        level=config.logging.level,
        console=config.logging.console
    )

    print(f"[INFO] Backtest configuration loaded: {args.config}")

    # -------------------------------------
    # Load strategy definition 
    # -------------------------------------

    signal_functions, strategy_cfg = load_strategy(
        args.strategy_file,
        args.strategy_name
    )

    print(f"[INFO] Strategy loaded: '{args.strategy_name}' from {args.strategy_file}")


    # --------------------------------------
    # Load market data 
    # --------------------------------------

    # using load_bars() from data.ingest_data 

    assets = strategy_cfg.get("assets",[])
    timeframe = strategy_cfg.get("timeframe", "1h")

    start_date=config.backtest.start_date
    end_date=config.backtest.end_date

    bars = load_bars(
            assets=assets,
            timeframe=timeframe,
            start_date=start_date,
            end_date=end_date
        )

    if not bars:
        print("[ERROR] No market data available.")
        sys.exit(1)

    # -----------------------------------------
    # Initialize portfolio and execution engine
    # ------------------------------------------

    portfolio = Portfolio(
        initial_capital=Decimal(config.backtest.initial_capital)
    )

    execution = ExecutionBase()

    # -----------------------------------------
    # Initialize and run backtest engine
    # -----------------------------------------

    engine = BacktestEngine(
        strategy=strategy.signal_functions,   # or signal=signal_functions
        portfolio=portfolio,
        execution=execution
    )
    engine.run()

    print(f"[INFO] Backtest complete: {args.strategy_name}")
    print(f"Total trades executed: {len(engine.trades)}")
    for trade in engine.trades[:10]:        # show the first 10 trades for quick review
        print(trade)


# -------------------------------------
# Script Entry Point
# -------------------------------------

if __name__ == '__main__':
    main()


