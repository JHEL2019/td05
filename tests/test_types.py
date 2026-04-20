from datetime import datetime, UTC
from decimal import Decimal

from trading_system.core.types import Bar, TradeIntent, Trade, IntentType


def test_bar_creation():

    ts = datetime.now(UTC)

    bar = Bar(
        timestamp=ts,
        open=Decimal("100"),
        high=Decimal("110"),
        low=Decimal("95"),
        close=Decimal("105"),
        volume=Decimal("10")
    )

    assert bar.timestamp == ts
    assert bar.open == Decimal("100")
    assert bar.close == Decimal("105")
    assert bar.high == Decimal("110")
    assert bar.low == Decimal("95")
    assert bar.volume == Decimal("10")


def test_trade_intent():

    intent = TradeIntent(
        symbol="BTC",
        intent=IntentType.ENTER,
        quantity=Decimal("1"),
        price=Decimal("100")
    )

    assert intent.intent == IntentType.ENTER
    assert intent.quantity ==  Decimal("1")

def trade_trade_creation():

    trade = Trade(
        symbol="BTC",
        quantity=Decimal("1"),
        entry_price=Decimal("100"),
        entry_time=datetime.utcnow()
    )

    assert trade.quantity == Decimal("1")
