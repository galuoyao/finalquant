"""
配置文件 - 支持多数据源和可视化配置
"""

class Config:
    """全局配置类"""
    
    # 数据源配置
    DATA_SOURCES = {
        'tqsdk': {
            'handler': 'finalquant.data.tq_data.TqDataHandler',
            'params': {
                'csv_dir': 'data'
            }
        },
        'gm': {
            'handler': 'finalquant.data.gm_data.GMDataHandler',
            'params': {
                'token': None,  # 需要设置掘金token
                'realtime': False
            }
        }
    }
    
    # 执行器配置
    EXECUTION_HANDLERS = {
        'simulated': {
            'handler': 'finalquant.execution.simulated.SimulatedExecutionHandler',
            'params': {}
        },
        'tqsdk': {
            'handler': 'finalquant.execution.tq_execution.TqExecutionHandler',
            'params': {}
        },
        'gm': {
            'handler': 'finalquant.execution.gm_execution.GMExecutionHandler',
            'params': {
                'token': None  # 需要设置掘金token
            }
        }
    }
    
    # 可视化配置
    VISUALIZATION = {
        'plotly': {
            'handler': 'finalquant.visualization.plotly_visualizer.PlotlyVisualizer',
            'params': {}
        }
    }
    
    # 默认配置
    DEFAULT_DATA_SOURCE = 'tqsdk'
    DEFAULT_EXECUTION_HANDLER = 'simulated'
    DEFAULT_VISUALIZATION = 'plotly'
    
    @classmethod
    def get_data_handler_config(cls, source=None):
        """获取数据处理器配置"""
        source = source or cls.DEFAULT_DATA_SOURCE
        return cls.DATA_SOURCES.get(source)
    
    @classmethod
    def get_execution_handler_config(cls, handler=None):
        """获取执行处理器配置"""
        handler = handler or cls.DEFAULT_EXECUTION_HANDLER
        return cls.EXECUTION_HANDLERS.get(handler)
    
    @classmethod
    def get_visualization_config(cls, viz=None):
        """获取可视化配置"""
        viz = viz or cls.DEFAULT_VISUALIZATION
        return cls.VISUALIZATION.get(viz)
    
    @classmethod
    def set_gm_token(cls, token):
        """设置掘金API token"""
        if 'gm' in cls.DATA_SOURCES:
            cls.DATA_SOURCES['gm']['params']['token'] = token
        if 'gm' in cls.EXECUTION_HANDLERS:
            cls.EXECUTION_HANDLERS['gm']['params']['token'] = token