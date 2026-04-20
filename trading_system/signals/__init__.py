# trading_system/signals/__init__.py

"""
Signals package.

Importing this package outmatically registers all
available signal funtions with the signal registry.
"""

from .trend import *
from .momentum import *
from .volatility import *
