"""
核心模块 - 包含引擎、事件、配置、工厂等核心组件
"""

from .engine import EventEngine
from .events import Event, MarketEvent, SignalEvent, OrderEvent, FillEvent
from .config import Config, BacktestConfig, load_config, create_quick_config
from .factory import ComponentFactory, BacktestFactory, LiveTradingFactory
from .engines import BacktestEngine, LiveTradingEngine

__all__ = [
    'EventEngine',
    'Event', 'MarketEvent', 'SignalEvent', 'OrderEvent', 'FillEvent',
    'Config', 'BacktestConfig', 'load_config', 'create_quick_config',
    'ComponentFactory', 'BacktestFactory', 'LiveTradingFactory',
    'BacktestEngine', 'LiveTradingEngine'
]