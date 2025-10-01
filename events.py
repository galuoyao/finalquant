"""
定义事件类型
"""

class Event:
    """
    所有事件的基类
    """
    pass

class MarketEvent(Event):
    """
    市场事件，由DataHandler产生
    """
    def __init__(self, data):
        self.type = 'MARKET'
        self.data = data

class SignalEvent(Event):
    """
    处理策略产生的信号
    """
    def __init__(self, symbol, datetime, signal_type, strength):
        self.type = 'SIGNAL'
        self.symbol = symbol
        self.datetime = datetime
        self.signal_type = signal_type  # 'LONG', 'SHORT', 'EXIT'
        self.strength = strength  # 信号强度

class OrderEvent(Event):
    """
    处理发送给执行系统的订单
    """
    def __init__(self, symbol, order_type, quantity, direction):
        self.type = 'ORDER'
        self.symbol = symbol
        self.order_type = order_type  # 'MKT' or 'LMT'
        self.quantity = quantity
        self.direction = direction  # 'BUY' or 'SELL'

class FillEvent(Event):
    """
    处理订单成交回报
    """
    def __init__(self, timeindex, symbol, exchange, quantity, direction, fill_cost, commission=0.0):
        self.type = 'FILL'
        self.timeindex = timeindex
        self.symbol = symbol
        self.exchange = exchange
        self.quantity = quantity
        self.direction = direction
        self.fill_cost = fill_cost
        self.commission = commission