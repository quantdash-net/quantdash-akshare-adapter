"""Run explicitly with a scoped live key. Only aggregate evidence is emitted."""

import os
import sys
from importlib.metadata import version

from quantdash_akshare import AdapterError, stock_zh_a_hist_em
from quantdash_akshare.compare import compare_daily

# Shanghai, Shenzhen, Beijing. Shenzhen also exercises a leading-zero symbol.
_SAMPLES = ("600519", "000001", "920799")
_FIRST, _LAST = "20260701", "20260831"


def main():
    if not os.environ.get("QUANTDASH_API_KEY", "").strip():
        print("BLOCKED: QUANTDASH_API_KEY missing; no online request made", file=sys.stderr)
        return 2
    try:
        import akshare
    except ImportError:
        print("BLOCKED: comparison dependency akshare missing", file=sys.stderr)
        return 2
    print("SDK:", version("quantdash"), "| akshare:", version("akshare"))
    failed = False
    for code in _SAMPLES:
        try:
            actual = stock_zh_a_hist_em(code, start_date=_FIRST, end_date=_LAST)
            if actual.empty or not actual["股票代码"].eq(code).all():
                raise ValueError("empty or wrong symbol")
            if str(actual["日期"].iloc[0].date()) != "2026-07-01":
                raise ValueError("first date")
            if str(actual["日期"].iloc[-1].date()) != "2026-08-31":
                raise ValueError("last date")
        except (AdapterError, ValueError) as exc:
            label = str(exc) if isinstance(exc, AdapterError) else "日期边界、代码或空表异常"
            print(f"FAIL {code}: QuantDash 日线，{label}", file=sys.stderr)
            failed = True
            continue
        try:
            old = akshare.stock_zh_a_hist_em(
                symbol=code, period="daily", start_date=_FIRST,
                end_date=_LAST, adjust="",
            )
            result = compare_daily(actual, old)
        except Exception:
            print(f"FAIL {code}: AKShare 对照源不可用或不符合数据约定", file=sys.stderr)
            failed = True
            continue
        print(f"{code}: {result}")
        if (
            result.matched < 40 or result.compared_ma20 < 20
            or result.only_adapter or result.only_akshare
            or result.first_ohlc_difference or result.max_ma20_difference > 0.0050001
        ):
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
