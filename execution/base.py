"""
执行处理器的抽象基类
"""

from abc import ABC, abstractmethod
from finalquant.core.events import OrderEvent


class ExecutionHandler(ABC):
    """
    ExecutionHandler 是一个抽象基类，提供所有后续执行处理类的接口。
    """

    @abstractmethod
    def execute_order(self, event: OrderEvent) -> None:
        """
        接收一个 OrderEvent 并执行它
        
        Args:
            event: 订单事件对象
        """
        raise NotImplementedError("Should implement execute_order()")