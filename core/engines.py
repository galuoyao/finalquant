"""
引擎类定义 - 包含回测引擎和实盘交易引擎
"""

class BacktestEngine:
    """回测引擎类"""
    
    def __init__(self, events, data_handler, strategy, portfolio, execution_handler):
        self.events = events
        self.data_handler = data_handler
        self.strategy = strategy
        self.portfolio = portfolio
        self.execution_handler = execution_handler
    
    def run(self):
        """运行回测"""
        print("开始回测...")
        self.events.start()
        
        while self.data_handler.continue_backtest:
            # 更新K线数据
            self.data_handler.update_bars()
            
            # 处理事件队列
            while not self.events._queue.empty():
                try:
                    event = self.events._queue.get(block=False)
                    self.events._process(event)
                except Exception:
                    break
        
        self.events.stop()
        print("回测完成")


class LiveTradingEngine:
    """实盘交易引擎类"""
    
    def __init__(self, events, data_handler, strategy, portfolio, execution_handler):
        self.events = events
        self.data_handler = data_handler
        self.strategy = strategy
        self.portfolio = portfolio
        self.execution_handler = execution_handler
    
    def run(self):
        """运行实盘交易"""
        print("开始实盘交易...")
        self.events.start()
        
        try:
            while True:
                # 处理实时数据
                self.data_handler.update_bars()
                
                # 处理事件队列
                while not self.events._queue.empty():
                    try:
                        event = self.events._queue.get(block=False)
                        self.events._process(event)
                    except Exception:
                        break
        except KeyboardInterrupt:
            print("用户中断交易")
        finally:
            self.events.stop()
            print("实盘交易结束")