# trading_system/signals/registry.py

"""
Signal Registery.

This module maintains a registry of all available signal
functions within the trading system.

Signals are registerd with the @register_signal decorator.
The registry enables dynamic loading of signals based on
configuration files without requiring hadrdcoded imports.
"""

from typing import Callable, Dict
import pandas as pd


SignalFunction = Callable[..., pd.Series]


_SIGNAL_REGISTRY: Dict[str, SignalFunction] = {}


def register_signal(name: str) -> Callable:
    """
    Decorator used to register signal functions.

    Parameters
    ----------
    name : str
        Unique name of the signal.

    Returns
    -------
    Callable
        Decorated function.
    """
    def decorator(func: SignalFunction) -> SignalFunction:

        if name in _SIGNAL_REGISTRY:
            raise ValueError(f"Signal '{name}' already registered. ")

        _SIGNAL_REGISTRY[name] = func

        return func
    return decorator


def get_signal(name: str) -> SignalFunction:
    """
    Retreive a signal function from the registry.

    Parameters
    ----------
    name : str
        Registered signal name.

    Returns
    -------
    SignalFunction
        Signal Function.

    Raises
    ------
    KeyError
        If signal is not registered.
    """

    if name not in _SIGNAL_REGISTRY:
        raise KeyError(f"Signal '{name}' not found in registry.")

    return _SIGNAL_REGISTRY[name]


def list_signals() -> Dict[str, SignalFunction]:
    """
    Return all registered signals.

    Returns
    -------
    Dict[str, SignalFunction]
    """

    return dict(_SIGNAL_REGISTRY)



def compute_signal(
    name: str,
    data: pd.DataFrame,
    **params
) -> pd.Series:
    """
    Compute a signal by name.

    Parameters
    ----------
    name : str
        Signal name

    data : pd.DataFrame
        Market data

    params : dict
        Signal parameters.

    Returns
    -------
    pd.Series
    """

    func = get_signal(name)

    result = func(data, **params)

    if not isinstance(result, pd.Series):
        raise TypeError(f"Signal '{name}' must return pandas series.")

    return result 
