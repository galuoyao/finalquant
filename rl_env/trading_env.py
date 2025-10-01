"""
与 ElegantRL 对接的 Gym 环境
"""

import gymnasium as gym
from gymnasium import spaces
import numpy as np

from ..engine import EventEngine
from ..events import SignalEvent


class TradingEnv(gym.Env):
    """
    一个符合 Gym 接口的交易环境
    """
    def __init__(self, bars, portfolio, initial_capital=100000.0):
        self.bars = bars
        self.portfolio = portfolio
        self.initial_capital = initial_capital

        # 动作空间: 0: 持有, 1: 买入, 2: 卖出
        self.action_space = spaces.Discrete(3)

        # 状态空间: N个时间步的 OHLCV 数据
        self.observation_space = spaces.Box(low=0, high=np.inf, shape=(10, 5), dtype=np.float32)

    def reset(self):
        self.portfolio.reset()
        self.bars.reset()
        return self._get_observation()

    def _get_observation(self):
        # 获取最近10个时间步的数据
        bars = self.bars.get_latest_bars(self.bars.symbol_list[0], N=10)
        # 仅使用 OHLCV
        obs = np.array([[b[2], b[3], b[4], b[5], b[6]] for b in bars])
        return obs

    def step(self, action):
        # 1. 将 action 转换为 SignalEvent
        self._handle_action(action)

        # 2. 驱动交易引擎运行一个时间步
        self.bars.update_bars()

        # 3. 从 portfolio 获取 state 和 reward
        obs = self._get_observation()
        reward = self.portfolio.current_holdings['total'] - self.initial_capital
        done = not self.bars.continue_backtest

        return obs, reward, done, False, {}

    def _handle_action(self, action):
        symbol = self.bars.symbol_list[0]
        latest_datetime = self.bars.get_latest_bar_datetime(symbol)

        if action == 1:  # 买入
            signal = SignalEvent(symbol, latest_datetime, 'LONG', 1.0)
            self.portfolio.update_signal(signal)
        elif action == 2:  # 卖出
            signal = SignalEvent(symbol, latest_datetime, 'SHORT', 1.0)
            self.portfolio.update_signal(signal)

    def render(self, mode='human'):
        pass