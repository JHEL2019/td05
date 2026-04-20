from decimal import  Decimal
from datetime import datetime, UTC

from trading_system.portfolio.portfolio import Portfolio
from trading_system.core.types import Trade

def test_portfolio_updates_position():

    portfolio = Portfolio(initial_capital=Decimal("10000"))

    trade = Trade(
        symbol="BTC",
        quantity=Decimal("1"),
        entry_price=Decimal("100"),
        entry_time=datetime.now(UTC)
    )

    portfolio.update([trade])

    assert portfolio.positions["BTC"] == Decimal("1")
