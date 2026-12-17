"""Obtain one bounded historical unadjusted daily series with your own key."""

import argparse
from datetime import date, timedelta

from quantdash_akshare import AdapterError, stock_zh_a_hist_em


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="600519")
    parser.add_argument(
        "--start-date", default=(date.today() - timedelta(days=60)).strftime("%Y%m%d")
    )
    parser.add_argument(
        "--end-date", default=(date.today() - timedelta(days=2)).strftime("%Y%m%d")
    )
    args = parser.parse_args()
    try:
        bars = stock_zh_a_hist_em(
            args.symbol,
            start_date=args.start_date,
            end_date=args.end_date,
        )
    except (AdapterError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    if bars.empty:
        parser.exit(2, "返回空表；请核对代码、日期和账户的历史权限。\n")
    print(
        "成功取得",
        len(bars),
        "根日 K；首日、尾日：",
        bars["日期"].iloc[0].date(),
        bars["日期"].iloc[-1].date(),
    )
    print("可计算的 20 日均线点数：", bars["收盘"].rolling(20).mean().notna().sum())


if __name__ == "__main__":
    main()
