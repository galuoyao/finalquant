#!/usr/bin/env python
"""
SA601周行情数据获取脚本
这是一个简单的入口点脚本，可以从任何位置运行
"""

import sys
import os

# 获取当前脚本所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 添加项目根目录到Python路径
project_root = os.path.dirname(current_dir)  # C:\repo\future
sys.path.insert(0, project_root)

# 导入并运行主脚本
if __name__ == "__main__":
    try:
        # 导入主脚本的函数
        from finalquant.testnb.get_sa601_weekly import (
            get_sa601_weekly_data, 
            get_sa601_minute_data, 
            demo_gm_data_handler
        )
        
        print("=== SA601周行情数据获取脚本 ===")
        print("正在获取过去一周的SA601合约数据...")
        
        # 获取过去一周的日线数据
        weekly_data = get_sa601_weekly_data()
        
        # 如果获取到数据，尝试获取最新交易日的分钟线数据
        if weekly_data is not None and len(weekly_data) > 0:
            latest_date = weekly_data['eob'].max().strftime('%Y-%m-%d')
            print(f"\n正在获取 {latest_date} 的分钟线数据...")
            minute_data = get_sa601_minute_data(latest_date)
        
        # 演示使用finalquant封装的GMDataHandler
        demo_gm_data_handler()
        
        print("\n=== 数据获取完成 ===")
        
    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保您在正确的项目目录中运行此脚本")
        sys.exit(1)
    except Exception as e:
        print(f"运行错误: {e}")
        sys.exit(1)
