"""Compare one authorized A-share sample without exporting quotes."""
import argparse
from datetime import date

import akshare as ak
import pandas as pd
import quantdash_akshare as q


def bars(frame):
    data = frame.rename(columns=dict(date="日期", open="开盘", close="收盘",
                                     high="最高", low="最低", volume="成交量"))
    data = data.set_index(pd.to_datetime(data["日期"], errors="raise").dt.date)
    data = data[["开盘", "最高", "最低", "收盘", "成交量"]].astype(float)
    if data.empty or data.index.has_duplicates or data.index.hasnans or data.isna().any().any():
        raise ValueError("空表、重复日期或缺失数据")
    return data.sort_index()


def check(reference, source):
    common = reference.index.intersection(source.index)
    if common.empty:
        raise ValueError("无共同日期")
    a, b = reference.loc[common], source.loc[common]
    ratios = b["成交量"].div(a["成交量"].where(a["成交量"] > 0)).dropna()
    print("共同日期数", len(common), "仅 QuantDash", len(reference)-len(common),
          "仅对照源", len(source)-len(common))
    print("各列绝对价差最大值", (a-b).iloc[:, :4].abs().max().round(6).to_dict())
    print("对照源成交量 / QuantDash", len(ratios), "条", ratios.min(), ratios.max())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    parser.add_argument("--source", choices=["tx", "em", "both"], default="both")
    args = parser.parse_args()
    actual = bars(q.history("600519", start_date=args.start, end_date=args.end, adjust="qfq"))
    print("AKShare", ak.__version__)
    failed = False
    for method, symbol in [(ak.stock_zh_a_hist_em, "600519"), (ak.stock_zh_a_hist_tx, "sh600519")]:
        if args.source != "both" and not method.__name__.endswith("_" + args.source):
            continue
        print(method.__name__)
        try:
            check(actual, bars(method(symbol=symbol, start_date=args.start.strftime("%Y%m%d"),
                                      end_date=args.end.strftime("%Y%m%d"), adjust="qfq")))
        except Exception as exc:
            failed = True
            print("本来源未完成", type(exc).__name__)
    raise SystemExit(int(failed))
