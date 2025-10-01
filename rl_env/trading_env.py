"""
与 ElegantRL 对接的 Gym 环境
"""

import gymnasium as gym

class TradingEnv(gym.Env):
    """
    一个符合 Gym 接口的交易环境
    """
    def __init__(self, trading_engine):
        self.engine = trading_engine
        # 定义 observation_space 和 action_space

    def reset(self):
        # 重置交易引擎
        pass

    def step(self, action):
        # 1. 将 action 转换为 SignalEvent
        # 2. 驱动交易引擎运行一个时间步
        # 3. 从 portfolio 获取 state 和 reward
        pass

    def render(self, mode='human'):
        pass