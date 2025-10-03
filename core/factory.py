"""
工厂模块 - 动态创建组件实例
"""

import importlib


class ComponentFactory:
    """组件工厂类"""
    
    @staticmethod
    def create_data_handler(events, symbol_list, source=None, **kwargs):
        """创建数据处理器"""
        from finalquant.core.config import Config
        config = Config.get_data_handler_config(source)
        
        if not config:
            raise ValueError(f"不支持的数据源: {source}")
        
        handler_class = ComponentFactory._import_class(config['handler'])
        params = dict(config['params'], **kwargs)
        
        return handler_class(events, symbol_list, **params)
    
    @staticmethod
    def create_execution_handler(events, handler=None, **kwargs):
        """创建执行处理器"""
        from finalquant.core.config import Config
        config = Config.get_execution_handler_config(handler)
        
        if not config:
            raise ValueError(f"不支持的执行处理器: {handler}")
        
        handler_class = ComponentFactory._import_class(config['handler'])
        params = dict(config['params'], **kwargs)
        
        return handler_class(events, **params)
    
    @staticmethod
    def create_visualizer(viz=None, **kwargs):
        """创建可视化器"""
        from finalquant.core.config import Config
        config = Config.get_visualization_config(viz)
        
        if not config:
            raise ValueError(f"不支持的可视化器: {viz}")
        
        viz_class = ComponentFactory._import_class(config['handler'])
        params = dict(config['params'], **kwargs)
        
        return viz_class(**params)
    
    @staticmethod
    def _import_class(class_path):
        """动态导入类"""
        module_path, class_name = class_path.rsplit('.', 1)
        module = importlib.import_module(module_path)
        return getattr(module, class_name)


class BacktestFactory:
    """回测工厂类"""
    
    @staticmethod
    def create_backtest_engine(data_source=None, execution_handler=None, **kwargs):
        """创建回测引擎"""
        from finalquant.core.engines import BacktestEngine
        
        # 创建事件引擎
        from finalquant.core.engine import EventEngine
        events = EventEngine()
        
        # 创建数据处理器
        symbol_list = kwargs.get('symbol_list', ['CZCE.SA601'])
        data_handler = ComponentFactory.create_data_handler(
            events, symbol_list, data_source, **kwargs
        )
        
        # 创建执行处理器
        execution_handler = ComponentFactory.create_execution_handler(
            events, execution_handler, **kwargs
        )
        
        # 创建策略
        from finalquant.strategy.rule_based.breakout import BreakoutStrategy
        strategy = BreakoutStrategy(data_handler, events)
        
        # 创建投资组合
        from finalquant.portfolio.basic_portfolio import BasicPortfolio
        portfolio = BasicPortfolio(data_handler, events, **kwargs)
        
        # 创建回测引擎
        engine = BacktestEngine(
            events=events,
            data_handler=data_handler,
            strategy=strategy,
            portfolio=portfolio,
            execution_handler=execution_handler
        )
        
        return engine


class LiveTradingFactory:
    """实盘交易工厂类"""
    
    @staticmethod
    def create_live_engine(data_source='gm', execution_handler='gm', **kwargs):
        """创建实盘交易引擎"""
        from finalquant.core.engines import LiveTradingEngine
        
        # 创建事件引擎
        from finalquant.core.engine import EventEngine
        events = EventEngine()
        
        # 创建数据处理器
        symbol_list = kwargs.get('symbol_list', ['CZCE.SA601'])
        data_handler = ComponentFactory.create_data_handler(
            events, symbol_list, data_source, realtime=True, **kwargs
        )
        
        # 创建执行处理器
        execution_handler = ComponentFactory.create_execution_handler(
            events, execution_handler, **kwargs
        )
        
        # 创建策略
        from finalquant.strategy.rule_based.breakout import BreakoutStrategy
        strategy = BreakoutStrategy(data_handler, events)
        
        # 创建投资组合
        from finalquant.portfolio.basic_portfolio import BasicPortfolio
        portfolio = BasicPortfolio(data_handler, events, **kwargs)
        
        # 创建实盘引擎
        engine = LiveTradingEngine(
            events=events,
            data_handler=data_handler,
            strategy=strategy,
            portfolio=portfolio,
            execution_handler=execution_handler
        )
        
        return engine