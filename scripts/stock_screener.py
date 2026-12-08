#!/usr/bin/env python3
"""
条件选股脚本（标准库版，开箱即用）

从 data/processed/ 读取股票指标 CSV，按估值/质量条件筛选并输出候选。
CSV 需包含列：代码,名称,行业,PE,PB,ROE,市值(亿)
（列名可通过 --columns 自定义，见 --help）

用法示例：
  python scripts/stock_screener.py --file data/processed/stocks.csv --pe-max 30 --roe-min 15
  python scripts/stock_screener.py --file data/processed/stocks.csv --industry 半导体 --top 10
"""

import argparse
import csv
import os
import sys


def load_stocks(path, columns):
    """读取 CSV，返回股票字典列表"""
    if not os.path.exists(path):
        print(f"[错误] 文件不存在：{path}")
        sys.exit(1)

    stocks = []
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                item = {
                    "代码": row[columns["code"]].strip(),
                    "名称": row[columns["name"]].strip(),
                    "行业": row[columns.get("industry", "行业")].strip()
                    if columns.get("industry", "行业") in row else "",
                    "PE": float(row[columns["pe"]]) if row[columns["pe"]] else None,
                    "PB": float(row[columns["pb"]]) if row[columns["pb"]] else None,
                    "ROE": float(row[columns["roe"]]) if row[columns["roe"]] else None,
                    "市值": float(row[columns["cap"]]) if row[columns["cap"]] else None,
                }
                stocks.append(item)
            except (ValueError, KeyError) as e:
                # 单行数据异常则跳过，不中断整体筛选
                continue
    return stocks


def screen(stocks, args):
    """按条件筛选"""
    result = []
    for s in stocks:
        if args.pe_max is not None and (s["PE"] is None or s["PE"] > args.pe_max):
            continue
        if args.pe_min is not None and (s["PE"] is None or s["PE"] < args.pe_min):
            continue
        if args.pb_max is not None and (s["PB"] is None or s["PB"] > args.pb_max):
            continue
        if args.roe_min is not None and (s["ROE"] is None or s["ROE"] < args.roe_min):
            continue
        if args.cap_min is not None and (s["市值"] is None or s["市值"] < args.cap_min):
            continue
        if args.industry and args.industry not in s["行业"]:
            continue
        result.append(s)
    return result


def sort_stocks(stocks, by):
    """排序：PE 升序 / ROE 降序 / 市值降序"""
    key_map = {
        "pe": lambda s: s["PE"] if s["PE"] is not None else float("inf"),
        "roe": lambda s: -(s["ROE"] if s["ROE"] is not None else float("-inf")),
        "cap": lambda s: -(s["市值"] if s["市值"] is not None else float("-inf")),
    }
    return sorted(stocks, key=key_map.get(by, key_map["pe"]))


def print_table(stocks):
    if not stocks:
        print("没有符合条件的股票。")
        return
    header = f"{'代码':<10}{'名称':<12}{'行业':<12}{'PE':>8}{'PB':>8}{'ROE':>8}{'市值(亿)':>10}"
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    for s in stocks:
        pe = f"{s['PE']:.2f}" if s["PE"] is not None else "-"
        pb = f"{s['PB']:.2f}" if s["PB"] is not None else "-"
        roe = f"{s['ROE']:.2f}" if s["ROE"] is not None else "-"
        cap = f"{s['市值']:.0f}" if s["市值"] is not None else "-"
        print(f"{s['代码']:<10}{s['名称']:<12}{s['行业']:<12}{pe:>8}{pb:>8}{roe:>8}{cap:>10}")
    print("-" * len(header))
    print(f"共 {len(stocks)} 只")


def main():
    parser = argparse.ArgumentParser(description="条件选股脚本（CSV 数据版）")
    parser.add_argument("--file", default="data/processed/stocks.csv", help="CSV 文件路径")
    parser.add_argument("--pe-max", type=float, help="市盈率上限")
    parser.add_argument("--pe-min", type=float, help="市盈率下限")
    parser.add_argument("--pb-max", type=float, help="市净率上限")
    parser.add_argument("--roe-min", type=float, help="ROE 下限（%%）")
    parser.add_argument("--cap-min", type=float, help="市值下限（亿）")
    parser.add_argument("--industry", help="行业关键词（模糊匹配）")
    parser.add_argument("--sort", choices=["pe", "roe", "cap"], default="pe", help="排序方式")
    parser.add_argument("--top", type=int, help="只显示前 N 只")
    args = parser.parse_args()

    # 默认列名，可通过修改此处适配自己的 CSV
    columns = {
        "code": "代码", "name": "名称", "industry": "行业",
        "pe": "PE", "pb": "PB", "roe": "ROE", "cap": "市值(亿)",
    }

    stocks = load_stocks(args.file, columns)
    print(f"已加载 {len(stocks)} 只股票\n")
    result = screen(stocks, args)
    result = sort_stocks(result, args.sort)
    if args.top:
        result = result[:args.top]
    print_table(result)


if __name__ == "__main__":
    main()
