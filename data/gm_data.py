"""
基于掘金API的数据处理器
"""

import pandas as pd
from typing import Dict, List, Optional, Tuple
from queue import Queue
from datetime import datetime, timedelta
from gm.api import set_token, history, current

from finalquant.data.base import DataHandler
from finalquant.events import MarketEvent


class GMDataHandler(DataHandler):
    """
    掘金数据模块，支持实时和历史数据
    """
    
    # 支持的时间频率映射
    FREQUENCY_MAP: Dict[str, str] = {
        '1s': '1s', '5s': '5s', '15s': '15s', '30s': '30s',
        '60s': '60s', '1m': '60s', '5m': '300s', '15m': '900s',
        '30m': '1800s', '1h': '3600s', '1d': '1d', '1w': '1w', '1M': '1M'
    }
    
    def __init__(self, events: Queue, symbol_list: List[str], 
                 token: Optional[str] = None, realtime: bool = False) -> None:
        """
        初始化掘金数据处理器
        
        Args:
            events: 事件引擎
            symbol_list: 合约代码列表
            token: 掘金API token
            realtime: 是否实时模式
        """
        self.events = events
        self.symbol_list = symbol_list
        self.realtime = realtime
        
        if token:
            set_token(token)
        
        self.symbol_data: Dict[str, pd.DataFrame] = {}
        self.latest_symbol_data: Dict[str, List[Tuple]] = {s: [] for s in symbol_list}
        self.continue_backtest = True
        
        if not realtime:
            self._prepare_historical_data()
        else:
            self._setup_realtime_data()

    def _prepare_historical_data(self) -> None:
        """准备历史数据"""
        comb_index = None
        for s in self.symbol_list:
            # 获取最近30天数据作为示例
            end_dt = datetime.now()
            start_dt = end_dt - timedelta(days=30)
            
            data = history(
                symbol=s,
                frequency='1d',
                start_time=start_dt.strftime('%Y-%m-%d'),
                end_time=end_dt.strftime('%Y-%m-%d'),
                fields='symbol,eob,open,high,low,close,volume'
            )
            
            if data:
                df = pd.DataFrame(data)
                df['eob'] = pd.to_datetime(df['eob'])
                df = df.sort_values('eob').reset_index(drop=True)
                self.symbol_data[s] = df
                
                if comb_index is None:
                    comb_index = df['eob']
                else:
                    comb_index = comb_index.union(df['eob'])
        
        # 统一时间索引
        for s in self.symbol_list:
            if s in self.symbol_data:
                self.symbol_data[s] = self.symbol_data[s].set_index('eob')
                self.symbol_data[s] = self.symbol_data[s].reindex(
                    index=comb_index, method='pad'
                ).reset_index()
        
        self.symbol_data_iter = {s: self.symbol_data[s].iterrows() for s in self.symbol_list}

    def _setup_realtime_data(self) -> None:
        """设置实时数据"""
        # 实时模式需要实现订阅逻辑
        # 这里简化处理，实际需要实现websocket订阅
        pass

    def get_latest_bars(self, symbol: str, N: int = 1) -> List[Tuple]:
        """返回最新的N个bar"""
        try:
            bars_list = self.latest_symbol_data[symbol]
        except KeyError:
            print(f"合约 {symbol} 不在数据集中")
            return []
        else:
            return bars_list[-N:]

    def get_latest_bar_value(self, symbol: str, val_type: str) -> Optional[float]:
        """获取最新bar的指定值"""
        val_map = {'open': 2, 'high': 3, 'low': 4, 'close': 5, 'volume': 6}
        latest_bar = self.get_latest_bars(symbol, 1)
        if latest_bar:
            return latest_bar[0][val_map[val_type]]
        return None

    def update_bars(self) -> None:
        """更新bars（回测模式）"""
        if self.realtime:
            # 实时模式需要不同的处理逻辑
            return
            
        for s in self.symbol_list:
            try:
                index, row = next(self.symbol_data_iter[s])
                bar = (s, row['eob'], row['open'], row['high'], row['low'], row['close'], row['volume'])
            except StopIteration:
                self.continue_backtest = False
            else:
                if bar is not None:
                    self.latest_symbol_data[s].append(bar)
                    self.events.put(MarketEvent(bar))

    def get_current_price(self, symbol: str) -> Optional[float]:
        """获取当前价格（实时模式）"""
        if not self.realtime:
            return self.get_latest_bar_value(symbol, 'close')
        
        try:
            current_data = current(symbols=symbol)
            if current_data:
                return current_data[0]['price']
        except Exception as e:
            print(f"获取当前价格失败: {e}")
        return None