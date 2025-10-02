"""
模拟执行处理器
"""

from execution.base import ExecutionHandler
from events import FillEvent


class SimulatedExecutionHandler(ExecutionHandler):
    """
    模拟的执行处理器，用于回测
    """
    def __init__(self, events, bars):
        self.events = events
        self.bars = bars

    def execute_order(self, event):
        if event.type == 'ORDER':
            # 模拟订单成交
            fill_event = FillEvent(
                timeindex=self.bars.get_latest_bars(event.symbol, N=1)[0][1],
                symbol=event.symbol,
                exchange='SIMULATED',
                quantity=event.quantity,
                direction=event.direction,
                fill_cost=self.bars.get_latest_bars(event.symbol, N=1)[0][5]  # 使用收盘价作为成交价
            )
            self.events.put(fill_event)