"""Synthetic example. Uses no credentials or network."""

from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from quantdash_akshare import stock_zh_a_hist_em


def demo():
    shanghai = ZoneInfo("Asia/Shanghai")
    start = datetime(2024, 1, 2, 15, tzinfo=shanghai)
    days = [start + timedelta(days=i) for i in range(35)]
    days = [day for day in days if day.weekday() < 5][:21]
    values = [10.0 + i / 10 for i in range(len(days))]
    raw = {
        "timestamp": [int(day.timestamp() * 1000) for day in days],
        "open": values,
        "close": values,
        "high": [value + 0.1 for value in values],
        "low": [value - 0.1 for value in values],
    }
    client = SimpleNamespace(klines=SimpleNamespace(get=lambda *_, **__: raw))
    data = stock_zh_a_hist_em(
        "000001", start_date="20240102", end_date="20240202", client=client,
    )
    assert len(data) == 21 and data["股票代码"].iat[0] == "000001"
    print("模拟数据：", len(data), "行；20 日均线尾值：", data["收盘"].rolling(20).mean().iat[-1])


if __name__ == "__main__":
    demo()
