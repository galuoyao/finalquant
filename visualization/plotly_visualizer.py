"""
基于Plotly的可视化模块
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class PlotlyVisualizer:
    """
    Plotly可视化器，支持K线图、资金曲线等
    """
    
    def __init__(self):
        self.default_config = {
            'increasing_line_color': 'red',
            'decreasing_line_color': 'green',
            'volume_color': 'blue',
            'ma_colors': ['orange', 'purple', 'brown', 'pink'],
        }

    def plot_kline(self, df, title="K线图", show_volume=True, ma_periods=None):
        """
        绘制K线图
        
        Args:
            df: 包含OHLCV数据的DataFrame
            title: 图表标题
            show_volume: 是否显示成交量
            ma_periods: 均线周期列表
        """
        if df.empty:
            raise ValueError("数据为空")
        
        # 计算均线
        if ma_periods:
            df = self._calculate_ma(df, ma_periods)
        
        # 创建子图
        if show_volume:
            fig = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.03,
                row_width=[0.2, 0.7]
            )
        else:
            fig = go.Figure()
        
        # 绘制K线
        candlestick = go.Candlestick(
            x=df.index if 'eob' not in df.columns else df['eob'],
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='K线'
        )
        
        if show_volume:
            fig.add_trace(candlestick, row=1, col=1)
        else:
            fig.add_trace(candlestick)
        
        # 添加均线
        if ma_periods:
            for i, period in enumerate(ma_periods):
                ma_col = f'MA{period}'
                if ma_col in df.columns:
                    ma_trace = go.Scatter(
                        x=df.index if 'eob' not in df.columns else df['eob'],
                        y=df[ma_col],
                        mode='lines',
                        name=ma_col,
                        line=dict(color=self.default_config['ma_colors'][i % len(self.default_config['ma_colors'])])
                    )
                    if show_volume:
                        fig.add_trace(ma_trace, row=1, col=1)
                    else:
                        fig.add_trace(ma_trace)
        
        # 添加成交量
        if show_volume and 'volume' in df.columns:
            volume_colors = []
            for i in range(len(df)):
                if df.iloc[i]['close'] >= df.iloc[i]['open']:
                    volume_colors.append(self.default_config['increasing_line_color'])
                else:
                    volume_colors.append(self.default_config['decreasing_line_color'])
            
            volume_trace = go.Bar(
                x=df.index if 'eob' not in df.columns else df['eob'],
                y=df['volume'],
                name='成交量',
                marker_color=volume_colors
            )
            fig.add_trace(volume_trace, row=2, col=1)
        
        # 更新布局
        fig.update_layout(
            title=title,
            xaxis_title='时间',
            yaxis_title='价格',
            xaxis_rangeslider_visible=False
        )
        
        return fig

    def plot_equity_curve(self, equity_data, title="资金曲线"):
        """
        绘制资金曲线
        
        Args:
            equity_data: 资金数据（DataFrame或字典）
            title: 图表标题
        """
        if isinstance(equity_data, dict):
            df = pd.DataFrame([equity_data])
        else:
            df = equity_data
        
        fig = go.Figure()
        
        if 'total' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index if 'datetime' not in df.columns else df['datetime'],
                y=df['total'],
                mode='lines',
                name='总资产'
            ))
        
        fig.update_layout(
            title=title,
            xaxis_title='时间',
            yaxis_title='资产'
        )
        
        return fig

    def plot_performance_metrics(self, performance_stats, title="绩效指标"):
        """
        绘制绩效指标
        
        Args:
            performance_stats: 绩效统计字典
            title: 图表标题
        """
        metrics = list(performance_stats.keys())
        values = list(performance_stats.values())
        
        fig = go.Figure(data=[go.Bar(x=metrics, y=values)])
        fig.update_layout(title=title)
        
        return fig

    def _calculate_ma(self, df, periods):
        """计算移动平均线"""
        df_copy = df.copy()
        for period in periods:
            df_copy[f'MA{period}'] = df_copy['close'].rolling(window=period).mean()
        return df_copy

    def save_plot(self, fig, filename, format='html'):
        """
        保存图表
        
        Args:
            fig: plotly图表对象
            filename: 文件名
            format: 格式（html, png, jpeg等）
        """
        if format == 'html':
            fig.write_html(filename)
        else:
            fig.write_image(filename, format=format)