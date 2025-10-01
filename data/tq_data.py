"""
基于 tqsdk 的数据处理器
"""

from .base import DataHandler

class TqDataHandler(DataHandler):
    """
    使用 tqsdk 获取实时和历史数据
    """
    def __init__(self, events, tq_api, symbols):
        self.events = events
        self.api = tq_api
        self.symbols = symbols
        self.symbol_data = {}
        self.latest_symbol_data = {}

        for sym in symbols:
            self.symbol_data[sym] = self.api.get_kline_serial(sym, 60)
            self.latest_symbol_data[sym] = []

    def get_latest_bars(self, symbol, N=1):
        """
        返回最新的 N 个 bar
        """
        try:
            return self.symbol_data[symbol][-N:]
        except KeyError:
            print("该 symbol 不可用。")
            return []

    def update_bars(self):
        """
        将最新的 bar 推送到数据序列中
        """
        self.api.wait_update()
        self.events.put(MarketEvent())