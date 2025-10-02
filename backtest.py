from __future__ import (absolute_import, division, print_function,
                        unicode_literals)

import datetime
import time
import queue

from data.tq_data import TqDataHandler
from engine import EventEngine
from execution.simulated import SimulatedExecutionHandler
from portfolio.basic_portfolio import BasicPortfolio
from strategy.rule_based.breakout import BreakoutStrategy


def main():
    # 创建事件引擎
    event_engine = EventEngine()

    # 设置回测参数
    symbol_list = ['SHFE.rb2410']
    initial_capital = 100000.0
    start_date = datetime.datetime(2024, 1, 1)
    end_date = datetime.datetime(2024, 1, 5)
    heartbeat = 0.0

    # 初始化数据处理器
    bars = TqDataHandler(event_engine, symbol_list, csv_dir='..')

    # 初始化策略
    strategy = BreakoutStrategy(bars, event_engine)

    # 初始化投资组合
    portfolio = BasicPortfolio(bars, event_engine, start_date, initial_capital)

    # 初始化模拟执行处理器
    broker = SimulatedExecutionHandler(event_engine, bars)

    # 注册事件处理器
    event_engine.register('MARKET', strategy.calculate_signals)
    event_engine.register('MARKET', portfolio.update_timeindex)
    event_engine.register('SIGNAL', portfolio.update_signal)
    event_engine.register('ORDER', broker.execute_order)
    event_engine.register('FILL', portfolio.update_fill)

    # 主事件循环 - 同步处理
    while True:
        # 更新K线
        if bars.continue_backtest:
            bars.update_bars()
        else:
            break

        # 处理所有待处理的事件
        while not event_engine._queue.empty():
            try:
                event = event_engine._queue.get(block=False)
                event_engine._process(event)
            except queue.Empty:
                break

        # 1秒心跳
        time.sleep(heartbeat)

    # 回测结束，输出绩效
    portfolio.create_equity_curve_dataframe()
    stats = portfolio.output_summary_stats()
    print("Backtest complete. Stats: ", stats)


if __name__ == "__main__":
    main()