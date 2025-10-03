finalquant 这个项目是有AI 生成的，相关文档在doc下面，它是基于ElegantRL与tqsdk-python 开发的通用可扩展框架，相关文档在finalquant/doc目录下

其中实现了一个叫早盘突破的策略
用于CZCE.SA601，只运行在早盘，开盘30分钟不交易，后续根据早盘的高点与低点，做突破，比如向高点突破时设置高点进行挂单，只挂一手，设置移动止损，即利润回撤5元平仓。开仓止损位是5元。



finalquant/
- __init__.py
- events.py : 定义所有事件类型 (MarketEvent, SignalEvent, etc.)
- engine.py : 包含事件引擎 (EventEngine)
- data/
  - __init__.py
  - base.py : 定义数据处理器 (DataHandler) 的抽象基类
  - tq_data.py : 实现基于 tqsdk 的数据处理器
- strategy/
  - __init__.py
  - base.py : 定义策略 (Strategy) 的抽象基类
  - rule_based/ : 存放规则策略
    - __init__.py
    - breakout.py : 早盘突破策略的实现
  - rl_based/ : 存放强化学习策略
    - __init__.py
    - elegant_rl_agent.py : 与 ElegantRL 集成的代理
- portfolio/
  - __init__.py
  - base.py : 定义投资组合 (Portfolio) 的抽象基类
  - basic_portfolio.py : 一个简单的投资组合实现
- execution/
  - __init__.py
  - base.py : 定义执行处理器 (ExecutionHandler) 的抽象基类
  - simulated.py : 模拟执行处理器
  - tq_execution.py : 基于 tqsdk 的实盘执行处理器
- rl_env/
  - __init__.py
  - trading_env.py : 实现与 ElegantRL 对接的 Gym 环境
- backtest.py : 回测主程序
- main.py : 实盘主程序
- config.py : 配置文件
- requirements.txt : 项目依赖