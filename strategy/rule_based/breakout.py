"""
早盘突破策略
"""

import datetime

from strategy.base import Strategy
from events import SignalEvent


class BreakoutStrategy(Strategy):
    """
    早盘突破策略
    """
    def __init__(self, bars, events, params=None):
        self.bars = bars
        self.events = events
        self.symbol_list = self.bars.symbol_list
        
        # 默认参数
        default_params = {
            'morning_start': datetime.time(9, 0),
            'morning_end': datetime.time(10, 0),
            'no_trade_minutes': 30,
            'stop_loss': 5.0,
            'trailing_stop': 5.0,
            'position_size': 1,
        }
        
        # 合并用户参数
        if params:
            default_params.update(params)
        self.params = default_params
        
        # 策略状态
        self.morning_high = {s: None for s in self.symbol_list}
        self.morning_low = {s: None for s in self.symbol_list}
        self.bought = {s: False for s in self.symbol_list}
        self.sold = {s: False for s in self.symbol_list}
        
        # 持仓信息（用于止损）
        self.positions = {s: 0 for s in self.symbol_list}
        self.entry_prices = {s: None for s in self.symbol_list}
        self.highest_profit = {s: 0.0 for s in self.symbol_list}

    def calculate_signals(self, event):
        """
        计算交易信号
        """
        if event.type == 'MARKET':
            s = event.data[0]
            latest_bar = event.data
            # latest_bar[1] 现在是datetime索引
            current_time = latest_bar[1].time()

            # 记录早盘高低点
            if self.params['morning_start'] <= current_time < self.params['morning_end']:
                print(f"[{latest_bar[1]}] Recording morning session: High={latest_bar[3]}, Low={latest_bar[4]}")
                if self.morning_high[s] is None or latest_bar[3] > self.morning_high[s]:
                    self.morning_high[s] = latest_bar[3]
                if self.morning_low[s] is None or latest_bar[4] < self.morning_low[s]:
                    self.morning_low[s] = latest_bar[4]
                print(f"[{latest_bar[1]}] Updated Morning High={self.morning_high[s]}, Morning Low={self.morning_low[s]}")

            # 判断突破
            if current_time >= self.params['morning_end']:
                print(f"[{latest_bar[1]}] Breakout check: Close={latest_bar[5]}, Morning High={self.morning_high[s]}, Morning Low={self.morning_low[s]}")
                if self.morning_high[s] is not None and not self.bought[s] and latest_bar[5] > self.morning_high[s]:
                    # 生成买入信号
                    print(f"[{latest_bar[1]}] LONG SIGNAL: Close ({latest_bar[5]}) > Morning High ({self.morning_high[s]})")
                    signal = SignalEvent(s, latest_bar[1], 'LONG', 1.0)
                    self.events.put(signal)
                    self.bought[s] = True

                if self.morning_low[s] is not None and not self.sold[s] and latest_bar[5] < self.morning_low[s]:
                    # 生成卖出信号
                    print(f"[{latest_bar[1]}] SHORT SIGNAL: Close ({latest_bar[5]}) < Morning Low ({self.morning_low[s]})")
                    signal = SignalEvent(s, latest_bar[1], 'SHORT', 1.0)
                    self.events.put(signal)
                    self.sold[s] = True