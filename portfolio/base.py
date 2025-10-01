"""
投资组合的抽象基类
"""

from abc import ABC, abstractmethod

class Portfolio(ABC):
    """
    Portfolio 是一个抽象基类，提供所有后续投资组合类的接口。
    """

    @abstractmethod
    def update_signal(self, event):
        """
        根据 SignalEvent 生成订单
        """
        raise NotImplementedError("Should implement update_signal()")

    @abstractmethod
    def update_fill(self, event):
        """
        根据 FillEvent 更新持仓
        """
        raise NotImplementedError("Should implement update_fill()")