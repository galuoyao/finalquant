"""
简单的投资组合实现
"""

from .base import Portfolio
from ..events import OrderEvent

class BasicPortfolio(Portfolio):
    """
    一个简单的投资组合，处理信号和成交，生成订单。
    """
    def __init__(self, bars, events, start_date, initial_capital=100000.0):
        self.bars = bars
        self.events = events
        self.start_date = start_date
        self.initial_capital = initial_capital

        self.all_positions = self.construct_all_positions()
        self.current_holdings = self.construct_current_holdings()

    def construct_all_positions(self):
        d = dict( (k,v) for k, v in [(s, 0) for s in self.symbol_list] )
        d['datetime'] = self.start_date
        return [d]

    def construct_current_holdings(self):
        d = dict( (k,v) for k, v in [(s, 0.0) for s in self.symbol_list] )
        d['cash'] = self.initial_capital
        d['commission'] = 0.0
        d['total'] = self.initial_capital
        return d

    def update_timeindex(self, event):
        # 更新持仓市值等
        pass

    def update_signal(self, event):
        if event.type == 'SIGNAL':
            order_event = self.generate_order(event)
            self.events.put(order_event)

    def generate_order(self, signal):
        # 在这里实现订单生成逻辑
        pass

    def update_fill(self, event):
        if event.type == 'FILL':
            # 更新持仓
            pass