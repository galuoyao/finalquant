"""
基于 tqsdk 的实盘执行处理器
"""

from .base import ExecutionHandler

class TqExecutionHandler(ExecutionHandler):
    """
    使用 tqsdk 与交易所交互
    """
    def __init__(self, events, tq_api):
        self.events = events
        self.api = tq_api

    def execute_order(self, event):
        if event.type == 'ORDER':
            # 使用 self.api.insert_order() 发送订单
            # 监听成交回报，并生成 FillEvent
            pass