# SA601数据获取脚本使用说明

## 问题解决

原始错误：
```
ImportError: attempted relative import with no known parent package
```

## 解决方案

1. **修复了相对导入问题**：将 `get_sa601_weekly.py` 中的相对导入改为绝对导入
2. **创建了便捷的入口点脚本**：`run_sa601_weekly.py`

## 使用方法

### 方法1：使用便捷脚本（推荐）
```bash
# 从项目根目录运行
python finalquant\run_sa601_weekly.py
```

### 方法2：直接运行原脚本
```bash
# 从项目根目录运行
python finalquant\testnb\get_sa601_weekly.py
```

## 功能说明

脚本会执行以下操作：
1. 获取SA601合约过去一周的日线数据
2. 显示行情分析（最高价、最低价、平均收盘价等）
3. 获取当前行情快照
4. 尝试获取最新交易日的分钟线数据
5. 演示使用finalquant封装的GMDataHandler

## 注意事项

- 确保您有有效的掘金API token
- 脚本会自动设置token（当前使用的是示例token）
- 需要安装相关依赖包（gm、pandas等）

## 输出示例

脚本会输出：
- 过去一周的日线行情数据表格
- 行情分析统计
- 当前行情快照
- GMDataHandler演示结果
