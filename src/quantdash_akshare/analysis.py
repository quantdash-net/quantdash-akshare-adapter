"""Check common AKShare call shapes without evaluating arguments or quoting them."""

import ast
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .daily import _MAX_DAYS
from .extended import ADJ, code

MAPPING = {
    "stock_zh_a_hist": "history",
    "stock_zh_a_hist_em": "history",
    "stock_zh_a_spot_em": "stock_zh_a_spot_em",
    "stock_zh_a_hist_min_em": "stock_zh_a_hist_min_em",
    "fund_etf_hist_em": "fund_etf_hist_em",
    "stock_hk_hist": "stock_hk_hist",
    "stock_us_hist": "stock_us_hist",
}

# Positional order in the source calls differs from the adapter's history().
_DAILY = ("symbol", "period", "start_date", "end_date", "adjust")
_MINUTE = ("symbol", "start_date", "end_date", "period", "adjust")
_MARKETS = {"fund_etf_hist_em": "ETF", "stock_hk_hist": "HK", "stock_us_hist": "US"}
_CODE_HINT = {
    "CN": "核对 A 股六位字符串代码、支持的代码段和交易所后缀。",
    "ETF": "核对沪深 ETF 的六位代码、品种和交易所后缀。",
    "HK": "港股代码须为五位字符串，注意保留前导零。",
    "US": "请核对美股代码，先去掉数字市场前缀再对照。",
}
_DYNAMIC = object()


def _arguments(node, order):
    if len(node.args) > len(order) or any(
        isinstance(a, ast.Starred) for a in node.args
    ):
        return None
    args = dict(zip(order, node.args))
    for kw in node.keywords:
        if kw.arg not in order or kw.arg in args:  # Also catches **kwargs.
            return None
        args[kw.arg] = kw.value
    return {
        name: value.value if isinstance(value, ast.Constant) else _DYNAMIC
        for name, value in args.items()
    }


def _parse_date(value):
    if isinstance(value, str):
        if re.fullmatch(r"[0-9]{8}", value):
            return datetime.strptime(value, "%Y%m%d")
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?", value):
            return datetime.fromisoformat(value)
    raise ValueError


def _date_issue(args, market, minute):
    if "start_date" not in args or "end_date" not in args:
        return "请明确起止日期，先选一小段已结束行情。"
    try:
        start = _parse_date(args["start_date"])
        end = _parse_date(args["end_date"])
    except ValueError:
        return "请核对起止日期，使用有效的年月日字符串或带时分秒的本地时间。"
    zone = {"US": "America/New_York", "HK": "Asia/Hong_Kong"}.get(
        market, "Asia/Shanghai"
    )
    today = datetime.now(ZoneInfo(zone)).date()
    if start > end:
        return "请检查起止日期顺序，并按交易所当地时间对齐。"
    if end.date() >= today:
        return "请先选已结束的交易日期，不含当日和未来。"
    if minute and start.date() < today - timedelta(days=365):
        return "分钟线请在最近 365 天内选取已结束的日期。"
    if not minute and (end.date() - start.date()).days >= _MAX_DAYS:
        return "单次日线最多 366 个自然日，请分段核对。"
    return None


def assess(call: str, node: ast.Call) -> tuple[str, str]:
    """Return a report category and a static, non-sensitive next step."""
    if call not in MAPPING:
        if call == "stock_zh_a_hist_tx":
            return "keep", "保留腾讯源调用，可另取同一标的对照复权价格与成交量单位。"
        return "keep", "暂无对应接口，请保留原调用。"
    if call == "stock_zh_a_spot_em":
        if node.args or node.keywords:
            return "review", "A 股快照按全市场查询，请先检查原调用的额外参数。"
        return "review", "先确认 A 股全市场快照权限，再核对名称等可选字段。"

    minute = call == "stock_zh_a_hist_min_em"
    args = _arguments(node, _MINUTE if minute else _DAILY)
    if args is None:
        return "review", "请展开或核对额外、重复的参数，按参数名逐项对照。"
    if _DYNAMIC in args.values():
        return "review", "参数在运行时确定，请核对实际代码、周期、复权和日期范围。"
    if minute:
        if args.get("period", "5") not in ("1", "5", "15", "30", "60"):
            return "review", "A 股分钟周期须用字符串指定，请核对支持的分钟间隔。"
    elif args.get("period", "daily") != "daily":
        return "review", "此入口只支持日线，周线和月线请保留原调用或另行聚合。"
    if args.get("adjust", "") not in ADJ:
        return "review", "请核对复权参数，扩展接口支持不复权、前复权和后复权。"

    market = _MARKETS.get(call, "CN")
    try:
        code(args.get("symbol"), market)
    except ValueError:
        return "review", _CODE_HINT[market]
    issue = _date_issue(args, market, minute)
    if issue:
        return "review", issue
    if minute:
        return "review", "先确认分钟线权限，再按交易时段核对时间戳与缺口。"
    if market == "ETF":
        return "review", "请确认代码对应沪深 ETF，再核对行情权限与成交量单位。"
    if market in ("HK", "US"):
        return "review", "先确认对应市场权限，再按当地交易日核对币种与复权口径。"
    if args.get("adjust"):
        return (
            "candidate",
            "可先用扩展日线核对复权基准和成交量单位，六列入口仅支持不复权。",
        )
    return "candidate", "可按参数名对照单股日线，先比交易日、开高低收和成交量单位。"
