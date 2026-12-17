"""Read-only market checks, emitting no price data, key or upstream body."""

from datetime import date, timedelta
import os
import quantdash_akshare as qa


def main():
    if not os.environ.get("QUANTDASH_API_KEY"):
        raise SystemExit("QUANTDASH_API_KEY not configured")
    end = date.today() - timedelta(days=2)
    start = end - timedelta(days=10)
    checks = [
        ("CN", lambda: qa.history("600519", start, end)),
        ("forward", lambda: qa.history("600519", start, end, "qfq")),
        ("backward", lambda: qa.history("600519", start, end, "hfq")),
        ("ETF", lambda: qa.fund_etf_hist_em("510300", start, end)),
        ("HK", lambda: qa.stock_hk_hist("00700", start, end)),
        ("US", lambda: qa.stock_us_hist("AAPL", start, end)),
        ("minute", lambda: qa.stock_zh_a_hist_min_em("600519", start, end)),
        ("quotes", qa.stock_zh_a_spot_em),
    ]
    failed = False
    for label, load in checks:
        try:
            frame = load()
            if frame.empty:
                raise ValueError()
            print(label, "OK", len(frame))
        except Exception as e:
            print(label, "FAILED", type(e).__name__)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
