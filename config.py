"""
配置文件
"""
import datetime

# ==================== 实盘交易配置 ====================
# tqsdk 认证信息
AUTH_KEY = "your_auth_key_here"

# ==================== 回测配置 ====================
class BacktestConfig:
    """回测配置类"""
    
    # 交易合约列表
    SYMBOLS = ["CZCE.SA2509"]  # 可以配置多个合约 (SA2509 = 2025年9月纯碱合约)
    
    # 回测日期范围
    START_DATE = datetime.datetime(2025, 9, 30, 9, 0, 0)  # 开始日期时间
    END_DATE = datetime.datetime(2025, 9, 30, 15, 0, 0)   # 结束日期时间
    
    # 资金配置
    INITIAL_CAPITAL = 100000.0  # 初始资金
    
    # 数据配置
    CSV_DIR = ".."  # CSV数据文件目录
    
    # 策略配置
    STRATEGY_PARAMS = {
        'morning_start': datetime.time(9, 0),   # 早盘开始时间
        'morning_end': datetime.time(11, 30),    # 早盘结束时间
        'no_trade_minutes': 30,                 # 开盘后不交易时间（分钟）
        'stop_loss': 5.0,                       # 止损点数
        'trailing_stop': 5.0,                   # 移动止损回撤点数
        'position_size': 1,                     # 每次交易手数
    }
    
    # 回测参数
    HEARTBEAT = 0.0  # 心跳间隔（秒）
    
    # 输出配置
    VERBOSE = True   # 是否显示详细日志
    SAVE_RESULTS = True  # 是否保存回测结果

# ==================== 预设配置 ====================
class PresetConfigs:
    """预设配置"""
    
    # 螺纹钢配置
    RB_CONFIG = {
        'SYMBOLS': ["SHFE.rb2410"],
        'START_DATE': datetime.datetime(2024, 1, 1, 9, 0, 0),
        'END_DATE': datetime.datetime(2024, 1, 1, 15, 0, 0),
    }
    
    # 甲醇配置
    MA_CONFIG = {
        'SYMBOLS': ["CZCE.MA601"],
        'START_DATE': datetime.datetime(2025, 9, 30, 9, 0, 0),
        'END_DATE': datetime.datetime(2025, 9, 30, 15, 0, 0),
    }
    
    # 豆粕配置  
    SA_CONFIG = {
        'SYMBOLS': ["CZCE.SA2509"],  # 2025年9月纯碱合约
        'START_DATE': datetime.datetime(2025, 9, 30, 9, 0, 0),
        'END_DATE': datetime.datetime(2025, 9, 30, 15, 0, 0),
    }

# ==================== 辅助函数 ====================
def load_config(config_name=None, **kwargs):
    """
    加载配置
    
    Args:
        config_name: 预设配置名称 ('RB', 'MA', 'SA')
        **kwargs: 自定义配置参数
    
    Returns:
        BacktestConfig: 配置对象
    """
    config = BacktestConfig()
    
    # 如果指定了预设配置
    if config_name:
        preset_configs = {
            'RB': PresetConfigs.RB_CONFIG,
            'MA': PresetConfigs.MA_CONFIG,
            'SA': PresetConfigs.SA_CONFIG,
        }
        
        if config_name in preset_configs:
            preset = preset_configs[config_name]
            for key, value in preset.items():
                setattr(config, key, value)
    
    # 应用自定义配置
    for key, value in kwargs.items():
        if hasattr(config, key.upper()):
            setattr(config, key.upper(), value)
        else:
            setattr(config, key, value)
    
    return config

def create_quick_config(symbol, date_str, start_time="09:00", end_time="15:00"):
    """
    快速创建配置
    
    Args:
        symbol: 合约代码，如 "CZCE.SA601"
        date_str: 日期字符串，如 "2025-09-30"
        start_time: 开始时间，如 "09:00"
        end_time: 结束时间，如 "15:00"
    
    Returns:
        BacktestConfig: 配置对象
    """
    from datetime import datetime
    
    # 解析日期
    date_parts = date_str.split('-')
    year, month, day = int(date_parts[0]), int(date_parts[1]), int(date_parts[2])
    
    # 解析时间
    start_hour, start_minute = map(int, start_time.split(':'))
    end_hour, end_minute = map(int, end_time.split(':'))
    
    config = BacktestConfig()
    config.SYMBOLS = [symbol]
    config.START_DATE = datetime(year, month, day, start_hour, start_minute, 0)
    config.END_DATE = datetime(year, month, day, end_hour, end_minute, 0)
    
    return config