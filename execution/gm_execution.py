"""
基于掘金API的执行处理器
"""

from typing import Optional
from queue import Queue
from .base import ExecutionHandler
from finalquant.core.events import FillEvent, OrderEvent


class GMExecutionHandler(ExecutionHandler):
    """
    掘金执行模块，支持实盘交易
    """
    def __init__(self, events: Queue, token: Optional[str] = None) -> None:
        """
        初始化掘金执行处理器
        
        Args:
            events: 事件队列
            token: 掘金API token
        """
        self.events = events
        self.token = token
        self.setup_api()

    def setup_api(self) -> None:
        """设置API连接"""
        if self.token:
            from gm.api import set_token
            set_token(self.token)
        # 实际使用时需要实现更完整的API初始化

    def execute_order(self, event: OrderEvent) -> None:
        """执行订单"""
        if event.type == 'ORDER':
            print(f"[GMExecution] Executing order: {event.symbol} "
                  f"{event.direction} {event.quantity}")
            
            # 模拟成交（实际需要调用掘金API）
            fill_event = FillEvent(
                timeindex=None,  # OrderEvent没有datetime属性
                symbol=event.symbol,
                exchange=self._get_exchange(event.symbol),
                quantity=event.quantity,
                direction=event.direction,
                fill_cost=self._get_fill_price(event),
                commission=self._calculate_commission(event)
            )
            
            self.events.put(fill_event)

    def _get_exchange(self, symbol: str) -> str:
        """根据合约代码获取交易所"""
        if symbol.startswith('CZCE'):
            return 'CZCE'
        elif symbol.startswith('SHFE'):
            return 'SHFE'
        elif symbol.startswith('DCE'):
            return 'DCE'
        elif symbol.startswith('CFFEX'):
            return 'CFFEX'
        else:
            return 'UNKNOWN'

    def _get_fill_price(self, event: OrderEvent) -> float:
        """获取成交价格（简化实现）"""
        # 实际需要查询当前市场价
        return 100.0  # 示例价格

    def _calculate_commission(self, event: OrderEvent) -> float:
        """计算手续费"""
        # 简化实现，实际需要根据交易所规则计算
        return event.quantity * 0.0001  # 万分之一手续费