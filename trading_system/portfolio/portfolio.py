# trading_system/risk/portfolio.py

"""
Portfolio ledger for the trading system.

The Portfolio acts as a **trade ledger** that records executed trades and
tracks the current positions and cash balance of the backtest.

Important:
This modie does NOT perform any risl management of position sizing.
Those responsibilities will be implemented in the Risk layer.

Current responsibilites:
- Track available cash
- Track open position
- Store executed trade history
- Update portfolio state when trades occur
"""

from decimal import Decimal
from typing import Dict, List

from trading_system.core.types import Trade


class Portfolio:
    """
    Portfolio ledger for executed trades.

    Attributes:
    initial_capital : Decimal
        Starting capital for the backtest.

    cash : Decimal
        Current available cash.

    positions : Dict[str, Decimal]
        Current poston sizes by symbol.

    trades : List[Trade]
        List of all executed trades.
    """

    def __init__(self, initial_capital: Decimal) -> None:
        """
        Initialize a new portfolio.

        Parameters
        ----------
        initial_capital  : Decimal
            Starting capital
        """
        self.initial_capital: Decimal = Decimal(initial_capital)
        self.cash: Decimal = Decimal(initial_capital)

        self.positions: Dict[str, Decimal] = {}
        self.trades: List[Trade] = []


    def update(self, trades: List[Trade]) -> None:
        """
        Update portfolio after trade execution.

        This method records trades and updates cash and positions.

        Parameters
        ----------
        trades : List[Trade]
            List of executed trades from the execution engine.
        """
        for trade in trades:

            # Record trade in Ledger
            self.trades.append(trade)

            # Update position
            current_position = self.positions.get(trade.symbol, Decimal("0"))
            new_position = current_position + trade.quantity
            self.positions[trade.symbol] = new_position

            # Update cash balance
            trade_value = trade.quantity * trade.entry_price
            self.cash  -= trade_value

    def get_position(self, symbol: str) -> Decimal:
        """
        Retrieve the current position size for a symbol.

        Parameters
        ----------
        symbol : str
            Asset symbol

        Returns
        -------
        Decimal
            Position quantity. Returns 0 if no position exists.
        """
        return self.position.get(symbol, Decimal("0"))


    def get_trade_history(self) -> List[Trade]:
        """
        Return the complete list of executed trades.

        Returns
        -------
        List[Trade]
            Trade history.
        """
        return self.trades


    def __repr__(self) -> str:
        """ Return a human-readable portfolio summary.  """
        return(
            f"Portfolio(cash={self.cash}, "
            f"positions={self.positions}, "
            f"trades={len(self.trades)})"
        )
