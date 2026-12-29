from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from contextlib import nullcontext
import re, math
import pandas as pd
from .daily import _MAX_DAYS, _new_client, _request_error, _symbol_code

ADJ = {"": "none", "qfq": "forward", "hfq": "backward"}
FIELDS = {
    "open": "开盘",
    "high": "最高",
    "low": "最低",
    "close": "收盘",
    "volume": "成交量",
    "amount": "成交额",
}


def code(s, market):
    if not isinstance(s, str):
        raise ValueError("use a string")
    s = s.upper()
    if market == "CN":
        return _symbol_code(s)[1]
    pat = {"ETF": r"[15]\d{5}", "HK": r"\d{5}", "US": r"[A-Z][A-Z0-9.-]{0,13}"}[market]
    suffix = ("SH" if s.startswith("5") else "SZ") if market == "ETF" else market
    s = s.removesuffix("." + suffix)
    if not re.fullmatch(pat, s) or s.endswith((".SH", ".SZ", ".BJ", ".HK", ".US")):
        raise ValueError("market/code mismatch")
    return s + "." + suffix


def history(
    symbol,
    start_date,
    end_date,
    adjust="",
    *,
    market="CN",
    period="daily",
    volume_divisor=1,
    client=None,
):
    full = code(symbol, market)
    if adjust not in ADJ or not math.isfinite(volume_divisor) or volume_divisor <= 0:
        raise ValueError("check adjust/volume_divisor")
    minute = period in ("1", "5", "15", "30", "60")
    if period != "daily" and not (minute and market == "CN"):
        raise ValueError("check period/market")
    zone = ZoneInfo(
        {"US": "America/New_York", "HK": "Asia/Hong_Kong"}.get(market, "Asia/Shanghai")
    )

    def parse(v, end):
        v = str(v)
        if not re.fullmatch(r"\d{8}|\d{4}-\d\d-\d\d(?: \d\d:\d\d:\d\d)?", v):
            raise ValueError("use YYYYMMDD or ISO date")
        dt = (
            datetime.strptime(v, "%Y%m%d") if len(v) == 8 else datetime.fromisoformat(v)
        ).replace(tzinfo=zone)
        return dt + (
            timedelta(days=1)
            if end and len(v) <= 10
            else timedelta(seconds=1)
            if end
            else timedelta()
        )

    lo = parse(start_date, False)
    stop = parse(end_date, True)
    today = datetime.now(zone).date()
    last = (stop - timedelta(microseconds=1)).date()
    if lo >= stop or last > today:
        raise ValueError("请按交易所当地时间核对日期顺序，结束日期不能在未来")
    if minute:
        if lo.date() < today - timedelta(days=365) or stop - lo > timedelta(days=365):
            raise ValueError("分钟线仅支持最近 365 天，不自动截断")
    elif (last - lo.date()).days >= _MAX_DAYS:
        raise ValueError("日线每次最多 366 个自然日，请分段查询")
    frames = []
    with nullcontext(client) if client is not None else _new_client() as q:
        while lo < stop:
            hi = min(lo + timedelta(days=7 if minute else 90), stop)
            a, b = int(lo.timestamp() * 1000), int(hi.timestamp() * 1000)
            try:
                d = q.klines.get(
                    full,
                    period=period + "m" if minute else "1d",
                    start_time=a,
                    end_time=b - 1,
                    count=5000,
                    adjust=ADJ[adjust],
                    to_dataframe=True,
                )
            except Exception as exc:
                raise _request_error(exc) from None
            if not d.empty:
                if len(d) >= 5000 or not d.timestamp.between(a, b - 1).all():
                    raise ValueError("unexpected or truncated window")
                frames.append(d[["timestamp", *FIELDS]].copy())
            lo = hi
    if not frames:
        raise ValueError("无可验证行情")
    d = pd.concat(frames, ignore_index=True).sort_values("timestamp")
    for col in FIELDS:
        d[col] = pd.to_numeric(d[col], errors="raise")
    if (
        d.timestamp.duplicated().any()
        or any(not d[k].map(math.isfinite).all() for k in FIELDS)
        or (d[["volume", "amount"]] < 0).any().any()
        or (d.low <= 0).any()
        or (d.low > d[["open", "close"]].min(axis=1)).any()
        or (d.high < d[["open", "close"]].max(axis=1)).any()
    ):
        raise ValueError("invalid bar")
    t = pd.to_datetime(d.pop("timestamp"), unit="ms", utc=True).dt.tz_convert(zone)
    d.insert(0, "股票代码", full.rsplit(".", 1)[0])
    d.insert(
        0, "时间" if minute else "日期", t.dt.tz_localize(None) if minute else t.dt.date
    )
    if d.iloc[:, 0].duplicated().any():
        raise ValueError("duplicate time")
    d.volume = d.volume / volume_divisor
    out = d.rename(columns=FIELDS).reset_index(drop=True)
    out.attrs.update(
        symbol=full,
        adjust=ADJ[adjust],
        volume_divisor=volume_divisor,
        timezone=str(zone),
    )
    return out


def stock_zh_a_hist_min_em(symbol, start_date, end_date, period="5", adjust="", **kw):
    return history(symbol, start_date, end_date, adjust, period=period, **kw)


def fund_etf_hist_em(symbol, start_date, end_date, adjust="", **kw):
    return history(symbol, start_date, end_date, adjust, market="ETF", **kw)


def stock_hk_hist(symbol, start_date, end_date, adjust="", **kw):
    return history(symbol, start_date, end_date, adjust, market="HK", **kw)


def stock_us_hist(symbol, start_date, end_date, adjust="", **kw):
    return history(symbol, start_date, end_date, adjust, market="US", **kw)


def stock_zh_a_spot_em(*, client=None):
    with nullcontext(client) if client is not None else _new_client() as q:
        try:
            d = q.quotes.get(universes="CN_Stock", to_dataframe=True).copy()
        except Exception as exc:
            raise _request_error(exc) from None
    if d.empty or d.symbol.duplicated().any():
        raise ValueError("empty or duplicate quotes")
    d["代码"] = d.symbol.str.split(".").str[0]
    return d.rename(
        columns={
            "symbol": "完整代码",
            "ext.name": "名称",
            "last_price": "最新价",
            "prev_close": "昨收",
            "volume": "成交量",
            "amount": "成交额",
            "ext.change_pct": "涨跌幅",
        }
    )


def compare_frames(left, right):
    key = "日期" if "日期" in left else "时间"
    if left.empty or right.empty:
        raise ValueError("empty sample")
    cols = [k for k in FIELDS.values() if k in left and k in right]
    if len(cols) < 4:
        raise ValueError("insufficient common fields")
    a = left.copy()
    b = right.copy()
    for d in [a, b]:
        d[key] = pd.to_datetime(d[key], errors="raise")
    z = a.merge(b, on=key, how="outer", indicator=True, validate="one_to_one")
    out = z[[key, "_merge"]].copy()
    for col in cols:
        out[col + "差"] = z[col + "_x"] - z[col + "_y"]
    return out
