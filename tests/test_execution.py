from decimal import Decimal
from datetime import datetime, UTC

from trading_system.execution.execution_base import ExecutionBase
from trading_system.core.types import TradeIntent, IntentType


def test_execution_creates_trade():

    execution = ExecutionBase()

    intent =  TradeIntent(
        symbol="BTC",
        intent=IntentType.ENTER,
        quantity=Decimal("1"),
        price=Decimal("100")
    )

    trades = execution.execute([intent])

    assert len(trades) == 1
    assert trades[0].entry_price == Decimal("100")


def test_execution_ignores_hold():

    execution = ExecutionBase()

    intent = TradeIntent(
        symbol="BTC",
        intent=IntentType.HOLD,
        quantity=Decimal("1"),
        price=None
    )

    trades = execution.execute([intent])

    assert trades == []
