"""
数据处理器的抽象基类
"""

from abc import ABC, abstractmethod

class DataHandler(ABC):
    """
    DataHandler 是一个抽象基类，提供所有后续数据处理类的接口。
    """

    @abstractmethod
    def get_latest_bars(self, symbol, N=1):
        """
        返回最新的 N 个 bar
        """
        raise NotImplementedError("Should implement get_latest_bars()")

    @abstractmethod
    def update_bars(self):
        """
        将最新的 bar 推送到数据序列中
        """
        raise NotImplementedError("Should implement update_bars()")