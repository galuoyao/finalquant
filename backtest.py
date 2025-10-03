from __future__ import (absolute_import, division, print_function,
                        unicode_literals)

import time
import queue
import sys
import os
from typing import Optional, TYPE_CHECKING
import pandas as pd

if TYPE_CHECKING:
    from finalquant.portfolio.basic_portfolio import BasicPortfolio
    from finalquant.core.config import BacktestConfig

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.tq_data import TqDataHandler
from core.engine import EventEngine
from execution.simulated import SimulatedExecutionHandler
from portfolio.basic_portfolio import BasicPortfolio
from strategy.rule_based.breakout import BreakoutStrategy
from core.config import BacktestConfig, load_config, create_quick_config


def main(config: Optional['BacktestConfig'] = None) -> \
        tuple['BasicPortfolio', list[tuple[str, str]]]:
    """
    主回测函数
    
    Args:
        config: 回测配置对象，如果为None则使用默认配置
    
    Returns:
        tuple: (portfolio, stats) 投资组合对象和统计数据
    """
    # 如果没有提供配置，使用默认配置
    if config is None:
        config = BacktestConfig()
    
    print(f"=== 回测配置 ===")
    print(f"合约: {config.SYMBOLS}")
    print(f"开始时间: {config.START_DATE}")
    print(f"结束时间: {config.END_DATE}")
    print(f"初始资金: {config.INITIAL_CAPITAL:,.2f}")
    print(f"数据目录: {config.CSV_DIR}")
    print(f"策略参数: {config.STRATEGY_PARAMS}")
    print("=" * 50)

    # 创建事件引擎
    event_engine = EventEngine()

    # 初始化数据处理器
    bars = TqDataHandler(event_engine, config.SYMBOLS, csv_dir=config.CSV_DIR)

    # 初始化策略（传入策略参数）
    strategy = BreakoutStrategy(bars, event_engine, params=config.STRATEGY_PARAMS)

    # 初始化投资组合
    portfolio = BasicPortfolio(bars, event_engine, config.START_DATE, config.INITIAL_CAPITAL)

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

        # 心跳间隔
        time.sleep(config.HEARTBEAT)

    # 回测结束，输出绩效
    portfolio.create_equity_curve_dataframe()
    stats = portfolio.output_summary_stats()
    
    print("\n" + "=" * 50)
    print("回测完成！")
    print("=" * 50)
    for stat_name, stat_value in stats:
        print(f"{stat_name}: {stat_value}")
    print("=" * 50)
    
    # 保存结果（如果配置了保存）
    if config.SAVE_RESULTS:
        save_results(portfolio, config)
    
    return portfolio, stats


def save_results(portfolio: 'BasicPortfolio', config: 'BacktestConfig') -> None:
    """保存回测结果，只保留仓位状态变化的记录（开仓、平仓等）
    
    Args:
        portfolio: 投资组合对象
        config: 回测配置对象
    """
    try:
        # 创建结果目录
        results_dir = "results"
        if not os.path.exists(results_dir):
            os.makedirs(results_dir)
        
        # 生成文件名
        symbol_str = "_".join(config.SYMBOLS).replace(".", "_")
        date_str = config.START_DATE.strftime("%Y%m%d")
        filename = f"{symbol_str}_{date_str}_backtest_results.csv"
        filepath = os.path.join(results_dir, filename)
        
        # 获取权益曲线数据
        equity_data = portfolio.equity_curve.copy()
        
        # 找出仓位发生变化的行（只关注合约持仓变化）
        # 只检查合约列（排除cash, commission, total, returns, equity_curve）
        position_columns = [col for col in equity_data.columns
                           if col not in ['cash', 'commission', 'total',
                                          'returns', 'equity_curve']]
        
        # 计算仓位变化
        position_changed_mask = pd.Series(
            [True] + [False] * (len(equity_data) - 1),
            index=equity_data.index)
        
        for i in range(1, len(equity_data)):
            current_positions = equity_data.iloc[i][position_columns]
            previous_positions = equity_data.iloc[i-1][position_columns]
            
            # 如果任何合约的仓位发生变化，则保留该行
            if not current_positions.equals(previous_positions):
                position_changed_mask.iloc[i] = True
        
        # 始终保留第一行（初始状态）和最后一行（最终状态）
        position_changed_mask.iloc[0] = True
        position_changed_mask.iloc[-1] = True
        
        # 过滤出仓位发生变化的行
        position_changes = equity_data[position_changed_mask]
        
        # 如果有仓位变化记录，添加变化类型标识
        if len(position_changes) > 1:
            position_changes = position_changes.copy()
            change_types = []
            
            for i in range(len(position_changes)):
                if i == 0:
                    change_types.append("INITIAL")
                elif i == len(position_changes) - 1:
                    change_types.append("FINAL")
                else:
                    # 分析变化类型
                    current_pos = position_changes.iloc[i][position_columns]
                    previous_pos = position_changes.iloc[i-1][position_columns]
                    
                    change_type = []
                    for symbol in position_columns:
                        curr_val = current_pos[symbol]
                        prev_val = previous_pos[symbol]
                        
                        if prev_val == 0 and curr_val != 0:
                            direction = "LONG" if curr_val > 0 else "SHORT"
                            change_type.append(f"OPEN_{direction}_{symbol}")
                        elif prev_val != 0 and curr_val == 0:
                            change_type.append(f"CLOSE_{symbol}")
                        elif (prev_val != 0 and curr_val != 0 and
                              prev_val != curr_val):
                            if abs(curr_val) > abs(prev_val):
                                change_type.append(f"ADD_{symbol}")
                            else:
                                change_type.append(f"REDUCE_{symbol}")
                    
                    change_types.append(
                        ";".join(change_type) if change_type else "UNKNOWN")
            
            position_changes['change_type'] = change_types
        
        # 保存过滤后的数据
        position_changes.to_csv(filepath)
        
        print(f"仓位变化记录已保存到: {filepath}")
        original_count = len(equity_data)
        filtered_count = len(position_changes)
        reduced_count = original_count - filtered_count
        print(f"原始记录数: {original_count}, "
              f"仓位变化记录数: {filtered_count} "
              f"(过滤掉 {reduced_count} 条无仓位变化记录)")
        
        # 打印仓位变化摘要
        if len(position_changes) > 1:
            print("\n仓位变化摘要:")
            for idx, row in position_changes.iterrows():
                if 'change_type' in row:
                    print(f"  {idx}: {row['change_type']}")
        
    except Exception as e:
        print(f"保存结果时出错: {e}")


def run_quick_backtest(symbol: str, date_str: str,
                      start_time: str = "09:00",
                      end_time: str = "15:00") -> \
        tuple['BasicPortfolio', list[tuple[str, str]]]:
    """
    快速回测函数
    
    Args:
        symbol: 合约代码，如 "CZCE.SA601"
        date_str: 日期字符串，如 "2025-09-30"
        start_time: 开始时间，如 "09:00"
        end_time: 结束时间，如 "15:00"
    
    Returns:
        tuple: (portfolio, stats) 投资组合对象和统计数据
    """
    config = create_quick_config(symbol, date_str, start_time, end_time)
    return main(config)


def run_preset_backtest(preset_name: str) -> \
        tuple['BasicPortfolio', list[tuple[str, str]]]:
    """
    运行预设配置回测
    
    Args:
        preset_name: 预设配置名称 ('RB', 'MA', 'SA')
    
    Returns:
        tuple: (portfolio, stats) 投资组合对象和统计数据
    """
    config = load_config(preset_name)
    return main(config)


if __name__ == "__main__":
    # 命令行参数处理
    if len(sys.argv) == 1:
        # 没有参数，使用默认配置
        main()
    elif len(sys.argv) == 2:
        # 一个参数，作为预设配置名称
        preset_name = sys.argv[1].upper()
        run_preset_backtest(preset_name)
    elif len(sys.argv) >= 3:
        # 多个参数，第一个是合约，第二个是日期
        symbol = sys.argv[1]
        date_str = sys.argv[2]
        start_time = sys.argv[3] if len(sys.argv) > 3 else "09:00"
        end_time = sys.argv[4] if len(sys.argv) > 4 else "15:00"
        run_quick_backtest(symbol, date_str, start_time, end_time)
    else:
        print("使用方法:")
        print("  python backtest.py                    # 使用默认配置")
        print("  python backtest.py SA                 # 使用预设配置")
        print("  python backtest.py CZCE.SA601 2025-09-30  # 快速配置")
        print("  python backtest.py CZCE.SA601 2025-09-30 09:00 15:00  "
              "# 完整配置")