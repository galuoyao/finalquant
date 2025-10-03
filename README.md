# FinalQuant 量化交易框架

## 项目概述

FinalQuant是一个基于事件驱动的量化交易框架，支持插件化架构和多数据源集成。框架深度集成了掘金API和Plotly可视化，提供完整的量化交易解决方案。

## 核心特性

- **插件化架构**: 支持多种数据源和执行器
- **事件驱动**: 松耦合的模块通信机制
- **多策略支持**: 规则策略和强化学习策略
- **可视化分析**: 基于Plotly的交互式图表
- **配置化管理**: 统一的配置和工厂模式

## 快速开始

### 安装依赖

```bash
pip install pandas plotly numpy
# 掘金API需要单独安装
pip install gm
```

### 基础使用

```python
from finalquant.core.config import Config
from finalquant.core.factory import BacktestFactory

# 配置掘金API
Config.set_gm_token('your_token_here')

# 创建回测引擎
engine = BacktestFactory.create_backtest_engine(
    data_source='gm',
    symbol_list=['CZCE.SA601'],
    strategy='breakout'
)

# 运行回测
results = engine.run_backtest()
```

### 可视化结果

```python
from finalquant.visualization.plotly_visualizer import PlotlyVisualizer

visualizer = PlotlyVisualizer()
fig = visualizer.plot_equity_curve(results['equity_curve'])
fig.show()
```

## 模块文档

框架采用模块化设计，各模块详细文档如下：

### [核心架构](doc/模块文档/01-核心架构.md)
- 事件驱动架构设计
- 模块通信机制
- 设计原则和扩展性

### [数据模块](doc/模块文档/02-数据模块.md)
- 多数据源支持（掘金API、天勤SDK）
- 统一数据接口
- 历史数据和实时行情

### [策略模块](doc/模块文档/03-策略模块.md)
- 规则策略（早盘突破等）
- 强化学习策略集成
- 策略开发和回测

### [执行模块](doc/模块文档/04-执行模块.md)
- 模拟和实盘执行
- 风险控制机制
- 订单管理

### [可视化模块](doc/模块文档/05-可视化模块.md)
- Plotly交互式图表
- K线图、资金曲线绘制
- 绩效指标可视化

### [配置和工厂模块](doc/模块文档/06-配置和工厂模块.md)
- 统一配置管理
- 组件工厂模式
- 插件扩展机制

## 项目结构

```
finalquant/
├── data/                 # 数据模块
│   ├── base.py           # 数据处理器基类
│   ├── tq_data.py        # 天勤数据源
│   └── gm_data.py        # 掘金数据源
├── strategy/              # 策略模块
│   ├── base.py           # 策略基类
│   ├── rule_based/       # 规则策略
│   └── rl_based/         # 强化学习策略
├── execution/            # 执行模块
│   ├── base.py           # 执行器基类
│   ├── simulated.py      # 模拟执行
│   ├── tq_execution.py   # 天勤执行
│   └── gm_execution.py   # 掘金执行
├── visualization/        # 可视化模块
│   ├── plotly_visualizer.py  # Plotly可视化
│   └── __init__.py
├── portfolio/            # 投资组合模块
├── rl_env/              # 强化学习环境
├── config.py            # 配置管理
├── factory.py           # 工厂模式
├── events.py            # 事件定义
├── engine.py            # 事件引擎
├── backtest.py          # 回测引擎
└── main.py              # 主程序
```

## 示例策略

### 早盘突破策略

框架内置早盘突破策略，适用于CZCE.SA601期货合约：

- 开盘30分钟不交易
- 根据早盘高低点做突破
- 移动止损设置（利润回撤5元平仓）

## 扩展开发

### 添加新数据源

```python
from finalquant.data.base import DataHandler

class CustomDataHandler(DataHandler):
    def get_latest_bar(self, symbol):
        # 实现数据获取逻辑
        pass
```

### 添加新策略

```python
from finalquant.strategy.base import Strategy

class CustomStrategy(Strategy):
    def calculate_signals(self, event):
        # 实现策略逻辑
        pass
```

## 环境要求

- Python 3.7+
- pandas, numpy, plotly
- 掘金API (可选)
- 天勤SDK (可选)

## 版本历史

### v2.0 - 掘金API和Plotly集成
- 深度集成掘金API数据源
- Plotly可视化模块
- 工厂模式和配置管理
- 插件化架构支持

### v1.0 - 基础框架
- 事件驱动架构
- 天勤SDK集成
- 早盘突破策略
- 基础回测功能

## 贡献指南

欢迎提交Issue和Pull Request来改进项目。

### 开发规范
- 遵循PEP 8编码规范
- 添加适当的文档字符串
- 编写单元测试
- 保持向后兼容性

## 免责声明

本框架仅用于学习和研究目的，不构成投资建议。使用本框架进行实际交易时，请自行承担风险。

---
最后更新时间: 2025年10月3日
版本: v2.0