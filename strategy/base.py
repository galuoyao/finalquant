"""
策略的抽象基类
"""

from abc import ABC, abstractmethod

class Strategy(ABC):
    """
    Strategy 是一个抽象基类，提供所有后续策略类的接口。
    """

    @abstractmethod
    def calculate_signals(self, event):
        """
        提供计算交易信号的逻辑
        """
        raise NotImplementedError("Should implement calculate_signals()")