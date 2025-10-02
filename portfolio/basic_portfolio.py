"""
简单的投资组合实现
"""

import datetime
import numpy as np
import pandas as pd

from portfolio.base import Portfolio
from events import OrderEvent


class BasicPortfolio(Portfolio):
    """
    一个简单的投资组合，处理信号和成交，生成订单。
    """
    def __init__(self, bars, events, start_date, initial_capital=100000.0):
        self.bars = bars
        self.events = events
        self.symbol_list = self.bars.symbol_list
        self.start_date = start_date
        self.initial_capital = initial_capital

        self.all_positions = self.construct_all_positions()
        self.current_holdings = self.construct_current_holdings()
        self.all_holdings = self.construct_all_holdings()

    def construct_all_positions(self):
        d = {s: 0 for s in self.symbol_list}
        d['datetime'] = self.start_date
        return [d]

    def construct_current_holdings(self):
        d = {s: 0.0 for s in self.symbol_list}
        d['cash'] = self.initial_capital
        d['commission'] = 0.0
        d['total'] = self.initial_capital
        return d

    def construct_all_holdings(self):
        d = self.construct_current_holdings()
        d['datetime'] = self.start_date
        return [d]

    def update_timeindex(self, event):
        if event.type == 'MARKET':
            s = event.data[0]
            latest_datetime = event.data[1]

            dp = dict((k, v) for k, v in [(s, 0) for s in self.symbol_list])
            dp['datetime'] = latest_datetime

            for s in self.symbol_list:
                dp[s] = self.current_holdings[s]

            self.all_positions.append(dp)

            dh = dict((k, v) for k, v in [(s, 0) for s in self.symbol_list])
            dh['datetime'] = latest_datetime
            dh['cash'] = self.current_holdings['cash']
            dh['commission'] = self.current_holdings['commission']
            dh['total'] = self.current_holdings['cash']

            for s in self.symbol_list:
                market_value = self.current_holdings[s] * self.bars.get_latest_bar_value(s, "close")
                dh[s] = market_value
                dh['total'] += market_value

            self.all_holdings.append(dh)

    def update_signal(self, event):
        if event.type == 'SIGNAL':
            print(f"[{event.datetime}] Received SIGNAL: {event.symbol} {event.signal_type}")
            order_event = self.generate_order(event)
            if order_event:
                print(f"[{event.datetime}] Generated ORDER: {order_event.symbol} {order_event.direction} {order_event.quantity}")
                self.events.put(order_event)

    def generate_order(self, signal):
        order = None
        symbol = signal.symbol
        direction = signal.signal_type
        strength = signal.strength

        mkt_quantity = 100
        cur_quantity = self.current_holdings[symbol]
        order_type = 'MKT'

        if direction == 'LONG' and cur_quantity == 0:
            order = OrderEvent(symbol, order_type, mkt_quantity, 'BUY')
        if direction == 'SHORT' and cur_quantity == 0:
            order = OrderEvent(symbol, order_type, mkt_quantity, 'SELL')
        if direction == 'EXIT' and cur_quantity > 0:
            order = OrderEvent(symbol, order_type, abs(cur_quantity), 'SELL')
        if direction == 'EXIT' and cur_quantity < 0:
            order = OrderEvent(symbol, order_type, abs(cur_quantity), 'BUY')
        return order

    def update_fill(self, event):
        if event.type == 'FILL':
            self.update_holdings_from_fill(event)

    def update_holdings_from_fill(self, fill):
        fill_dir = 0
        if fill.direction == 'BUY':
            fill_dir = 1
        if fill.direction == 'SELL':
            fill_dir = -1

        self.current_holdings[fill.symbol] += fill_dir * fill.quantity
        self.current_holdings['cash'] -= (fill_dir * fill.fill_cost * fill.quantity)
        self.current_holdings['commission'] += fill.commission

    def create_equity_curve_dataframe(self):
        curve = pd.DataFrame(self.all_holdings)
        curve.set_index('datetime', inplace=True)
        curve['returns'] = curve['total'].pct_change()
        curve['equity_curve'] = (1.0+curve['returns']).cumprod()
        self.equity_curve = curve

    def output_summary_stats(self):
        total_return = self.equity_curve['equity_curve'].iloc[-1]
        returns = self.equity_curve['returns']
        pnl = self.equity_curve['equity_curve']

        if returns.std() == 0:
            sharpe_ratio = 0.0
        else:
            sharpe_ratio = np.sqrt(252) * (returns.mean() / returns.std())

        # 更多指标
        stats = [("Total Return", "%.2f%%" % ((total_return - 1.0) * 100.0)),
                 ("Sharpe Ratio", "%.2f" % sharpe_ratio)]
        return stats