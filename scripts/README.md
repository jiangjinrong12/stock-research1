# 选股脚本

## stock_screener.py

基于 CSV 的条件选股脚本，纯 Python 标准库，无需安装依赖。

### 数据准备

把股票指标保存到 `data/processed/stocks.csv`，列名如下：

```csv
代码,名称,行业,PE,PB,ROE,市值(亿)
600519,贵州茅台,白酒,35.2,12.1,30.5,21000
002594,比亚迪,汽车,28.4,5.6,18.2,7800
```

> 数据文件已被 .gitignore 排除，不会上传到公开仓库。

### 用法

```bash
# PE 低于 30 且 ROE 高于 15%
python scripts/stock_screener.py --file data/processed/stocks.csv --pe-max 30 --roe-min 15

# 只看半导体行业，按 ROE 排序，取前 10
python scripts/stock_screener.py --file data/processed/stocks.csv --industry 半导体 --sort roe --top 10

# 查看全部参数
python scripts/stock_screener.py --help
```

### 自定义列名

如果你的 CSV 列名不同，修改脚本 `main()` 函数里的 `columns` 字典即可。

---
**免责声明：** 脚本仅为研究工具，筛选结果不构成投资建议。
