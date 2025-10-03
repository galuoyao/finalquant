"""
获取郑商所SA601合约过去一周行情数据
使用finalquant封装好的API
"""

import pandas as pd
from datetime import datetime, timedelta
from queue import Queue
import sys
import os

# 添加项目根目录到Python路径
# 当前文件路径: finalquant/testnb/get_sa601_weekly.py
# 需要添加 C:\repo\future 到Python路径
current_file_dir = os.path.dirname(os.path.abspath(__file__))  # finalquant/testnb
finalquant_dir = os.path.dirname(current_file_dir)  # finalquant
project_root = os.path.dirname(finalquant_dir)  # C:\repo\future
sys.path.insert(0, project_root)

# 使用绝对导入
from finalquant.data.gm_data import GMDataHandler
from finalquant.core.config import Config


def get_sa601_weekly_data():
    """获取SA601合约过去一周的行情数据"""
    
    # 设置掘金API token（需要用户自行配置）
    Config.set_gm_token('60963cea599fca8fa9ad48931fa78439869f7b59')
    
    # 合约代码
    symbol = 'CZCE.SA601'
    
    # 计算过去一周的日期范围
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    start_date_str = start_date.strftime('%Y-%m-%d')
    end_date_str = end_date.strftime('%Y-%m-%d')
    
    print(f"查询时间范围: {start_date_str} 到 {end_date_str}")
    
    try:
        # 直接使用掘金API获取历史数据
        from gm.api import set_token, history
        
        # 设置token
        set_token('60963cea599fca8fa9ad48931fa78439869f7b59')
        
        # 获取日线数据
        daily_data = history(
            symbol=symbol,
            frequency='1d',
            start_time=start_date_str,
            end_time=end_date_str,
            fields=('symbol,eob,open,high,low,close,volume,amount,'
                    'pre_close,position')
        )
        
        print(f"获取到 {len(daily_data)} 条日线数据")
        
        if daily_data:
            # 转换为DataFrame便于分析
            df_daily = pd.DataFrame(daily_data)
            df_daily['eob'] = pd.to_datetime(df_daily['eob'])
            df_daily = df_daily.sort_values('eob')
            
            print("\n过去一周CZCE.SA601日线行情:")
            columns = ['eob', 'open', 'high', 'low', 'close', 'volume', 
                      'amount', 'position']
            print(df_daily[columns].to_string(index=False))
            
            # 简单的数据分析
            df_daily['price_change'] = df_daily['close'] - df_daily['pre_close']
            df_daily['price_change_pct'] = (
                df_daily['price_change'] / df_daily['pre_close'] * 100
            ).round(2)
            
            print("\n过去一周行情分析:")
            print(f"最高价: {df_daily['high'].max()}")
            print(f"最低价: {df_daily['low'].min()}")
            print(f"平均收盘价: {df_daily['close'].mean():.2f}")
            print(f"总成交量: {df_daily['volume'].sum():,}")
            avg_volume = df_daily['volume'].mean()
            print(f"平均日成交量: {avg_volume:,.0f}")
            max_gain = df_daily['price_change_pct'].max()
            max_loss = df_daily['price_change_pct'].min()
            print(f"最大单日涨幅: {max_gain}%")
            print(f"最大单日跌幅: {max_loss}%")
            
            # 获取当前行情快照
            from gm.api import current
            current_data = current(symbols=symbol)
            print(f"\n{symbol} 当前行情快照:")
            if current_data:
                snapshot = current_data[0]
                print(f"当前价格: {snapshot.get('price', 'N/A')}")
                print(f"开盘价: {snapshot.get('open', 'N/A')}")
                print(f"最高价: {snapshot.get('high', 'N/A')}")
                print(f"最低价: {snapshot.get('low', 'N/A')}")
                print(f"成交量: {snapshot.get('cum_volume', 'N/A')}")
                print(f"成交额: {snapshot.get('cum_amount', 'N/A')}")
                print(f"持仓量: {snapshot.get('cum_position', 'N/A')}")
                print(f"更新时间: {snapshot.get('created_at', 'N/A')}")
            else:
                print("未获取到当前行情数据")
            
            return df_daily
        else:
            print("未获取到数据，请检查合约代码或时间范围")
            return None
            
    except Exception as e:
        print(f"获取数据时发生错误: {e}")
        return None


def get_sa601_minute_data(date_str):
    """获取指定日期的分钟线数据"""
    try:
        from gm.api import history
        
        symbol = 'CZCE.SA601'
        
        minute_data = history(
            symbol=symbol,
            frequency='60s',
            start_time=f"{date_str} 09:00:00",
            end_time=f"{date_str} 15:00:00",
            fields='symbol,eob,open,high,low,close,volume,amount'
        )
        
        print(f"\n获取到 {date_str} 交易日 {len(minute_data)} 条分钟线数据")
        
        if minute_data:
            df_minute = pd.DataFrame(minute_data)
            df_minute['eob'] = pd.to_datetime(df_minute['eob'])
            print("分钟线数据样本（前10条）:")
            columns = ['eob', 'open', 'high', 'low', 'close', 'volume']
            print(df_minute.head(10)[columns].to_string(index=False))
            return df_minute
        else:
            print("未获取到分钟线数据")
            return None
            
    except Exception as e:
        print(f"获取分钟线数据时发生错误: {e}")
        return None


def demo_gm_data_handler():
    """演示使用finalquant的GMDataHandler"""
    print("\n=== 演示使用finalquant的GMDataHandler ===")
    
    # 创建事件队列
    events = Queue()
    symbol_list = ['CZCE.SA601']
    
    try:
        # 创建GMDataHandler实例
        data_handler = GMDataHandler(
            events=events,
            symbol_list=symbol_list,
            token='60963cea599fca8fa9ad48931fa78439869f7b59',
            realtime=False
        )
        
        # 演示获取最新价格
        current_price = data_handler.get_current_price('CZCE.SA601')
        print(f"使用GMDataHandler获取的当前价格: {current_price}")
        
        # 演示获取历史数据（通过symbol_data属性）
        if (hasattr(data_handler, 'symbol_data') and 
            'CZCE.SA601' in data_handler.symbol_data):
            df = data_handler.symbol_data['CZCE.SA601']
            print(f"\nGMDataHandler中的历史数据条数: {len(df)}")
            if len(df) > 0:
                print("最新5条数据:")
                columns = ['eob', 'open', 'high', 'low', 'close', 'volume']
                print(df.tail(5)[columns].to_string(index=False))
                
    except Exception as e:
        print(f"使用GMDataHandler时发生错误: {e}")


if __name__ == "__main__":
    # 获取过去一周的日线数据
    weekly_data = get_sa601_weekly_data()
    
    # 如果获取到数据，尝试获取最新交易日的分钟线数据
    if weekly_data is not None and len(weekly_data) > 0:
        latest_date = weekly_data['eob'].max().strftime('%Y-%m-%d')
        minute_data = get_sa601_minute_data(latest_date)
    
    # 演示使用finalquant封装的GMDataHandler
    demo_gm_data_handler()
    
    print("\n=== 数据获取完成 ===")