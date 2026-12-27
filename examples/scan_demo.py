"""Scan this file with quantdash-migrate. No API calls run on import."""


def sample():
    import akshare as ak

    ak.stock_zh_a_hist(
        symbol="600519",
        period="daily",
        start_date="20261201",
        end_date="20261218",
        adjust="",
    )
    ak.stock_zh_a_hist(symbol="600519", period="weekly")
    ak.stock_zh_a_hist_tx(symbol="sh600519")
