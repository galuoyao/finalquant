"""
FinalQuant - 基于事件驱动的量化交易框架
"""

from .core import (
    EventEngine, Event, MarketEvent, SignalEvent, OrderEvent, FillEvent,
    Config, BacktestConfig, load_config, create_quick_config,
    ComponentFactory, BacktestFactory, LiveTradingFactory,
    BacktestEngine, LiveTradingEngine
)

__version__ = "1.0.0"
__author__ = "FinalQuant Team"

__all__ = [
    'EventEngine',
    'Event', 'MarketEvent', 'SignalEvent', 'OrderEvent', 'FillEvent',
    'Config', 'BacktestConfig', 'load_config', 'create_quick_config',
    'ComponentFactory', 'BacktestFactory', 'LiveTradingFactory',
    'BacktestEngine', 'LiveTradingEngine'
]