from decimal import Decimal
from datetime import datetime, UTC

from trading_system.backtest.engine import BacktestEngine
from trading_system.core.types import Bar, IntentType, TradeIntent
from trading_system.portfolio.portfolio import Portfolio
from trading_system.execution.execution_base import ExecutionBase

def signal(bar):
    return TradeIntent(
        symbol="BTC",
        intent=IntentType.ENTER,
        quantity=Decimal("1"),
        price=bar.close
    )

def test_full_pipeline():

    bar = Bar(
        timestamp=datetime.now(UTC),
        open=Decimal("100"),
        high=Decimal("110"),
        low=Decimal("95"),
        close=Decimal("105"),
        volume=Decimal("10")
    )

    portfolio=Portfolio(initial_capital=Decimal("10000"))
    execution=ExecutionBase()

    engine = BacktestEngine(
        signals=[signal],
        portfolio=portfolio,
        execution=execution
    )

    engine.run([bar])

    # After execution we expect a trade
    assert len(engine.portfolio.trades) == 1
