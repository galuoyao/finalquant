"""
基于 tqsdk 的数据处理器
"""

import os
import pandas as pd

from .base import DataHandler
from ..events import MarketEvent


class TqDataHandler(DataHandler):
    """
    天勤数据模块，用于回测
    """
    def __init__(self, events, symbol_list, csv_dir='.'):
        self.events = events
        self.symbol_list = symbol_list
        self.csv_dir = csv_dir
        self.symbol_data = {}
        self.latest_symbol_data = {s: [] for s in symbol_list}
        self.continue_backtest = True

        self._open_convert_csv_files()
        self.symbol_data_iter = {s: self.symbol_data[s].iterrows() for s in self.symbol_list}

    def _open_convert_csv_files(self):
        """
        打开CSV文件，并转换成pandas.DataFrame.
        """
        comb_index = None
        for s in self.symbol_list:
            self.symbol_data[s] = pd.read_csv(
                os.path.join(self.csv_dir, '%s.csv' % s),
                header=0, index_col=0, parse_dates=True
            ).sort_index()

            if comb_index is None:
                comb_index = self.symbol_data[s].index
            else:
                comb_index.union(self.symbol_data[s].index)

        for s in self.symbol_list:
            self.symbol_data[s] = self.symbol_data[s].reindex(
                index=comb_index, method='pad'
            )
            self.symbol_data[s]["returns"] = self.symbol_data[s]["close"].pct_change().fillna(0)
            self.symbol_data[s] = self.symbol_data[s].reset_index()

    def get_latest_bars(self, symbol, N=1):
        try:
            bars_list = self.latest_symbol_data[symbol]
        except KeyError:
            print("That symbol is not available in the historical data set.")
        else:
            return bars_list[-N:]

    def get_latest_bar_datetime(self, symbol):
        return self.latest_symbol_data[symbol][-1][1]

    def get_latest_bar_value(self, symbol, val_type):
        val_map = {'open': 2, 'high': 3, 'low': 4, 'close': 5, 'volume': 6}
        return self.latest_symbol_data[symbol][-1][val_map[val_type]]

    def update_bars(self):
        """
        将最新的K线推入数据序列中
        """
        for s in self.symbol_list:
            try:
                index, row = next(self.symbol_data_iter[s])
                bar = (s, row['datetime'], row['open'], row['high'], row['low'], row['close'], row['volume'])
            except StopIteration:
                self.continue_backtest = False
            else:
                if bar is not None:
                    self.latest_symbol_data[s].append(bar)
                    self.events.put(MarketEvent(bar))