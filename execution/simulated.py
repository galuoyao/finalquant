"""
模拟执行处理器
"""

from .base import ExecutionHandler
from ..events import FillEvent

class SimulatedExecutionHandler(ExecutionHandler):
    """
    模拟的执行处理器，用于回测
    """
    def __init__(self, events):
        self.events = events

    def execute_order(self, event):
        if event.type == 'ORDER':
            # 模拟订单成交
            fill_event = FillEvent(
                timeindex= # 从 bars 获取, 
                symbol=event.symbol, 
                exchange='SIMULATED', 
                quantity=event.quantity, 
                direction=event.direction, 
                fill_cost= # 从 bars 获取
            )
            self.events.put(fill_event)