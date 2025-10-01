"""
与 ElegantRL 集成的代理
"""

from ..base import Strategy

class ElegantRLAgent(Strategy):
    """
    使用 ElegantRL 模型作为策略
    """
    def __init__(self, bars, events, model_path):
        self.bars = bars
        self.events = events
        self.model = self.load_model(model_path)

    def load_model(self, model_path):
        # 在这里加载 ElegantRL 模型
        pass

    def calculate_signals(self, event):
        if event.type == 'MARKET':
            # 1. 从 self.bars 获取当前状态
            # 2. 使用 self.model 预测动作
            # 3. 将动作转换为 SignalEvent
            pass