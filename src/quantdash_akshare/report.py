"""Build one local HTML document. Scan data only enters escaped text nodes."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date
from html import escape
from importlib.resources import files
from string import Template

LABELS = {"candidate": "可先对照", "review": "需核对", "keep": "保留原调用"}


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    call: str
    target: str | None
    status: str
    reason: str


def summary(findings):
    totals = Counter(row.status for row in findings)
    return " · ".join(f"{text} {totals[key]}" for key, text in LABELS.items())


def _row(row):
    label = LABELS[row.status]
    target = f"q.{escape(row.target)}" if row.target else "—"
    return (
        f'<tr data-status="{row.status}">'
        f"<td><code>{escape(row.call)}</code>"
        f"<small><bdi>{escape(row.file)}:{row.line}</bdi></small></td>"
        f'<td><span class="badge {row.status}">{label}</span></td>'
        f"<td><code>{target}</code></td>"
        f"<td>{escape(row.reason)}</td></tr>"
    )


def _tips(findings):
    calls = {row.call for row in findings}
    tips = []
    if "stock_zh_a_hist_min_em" in calls:
        tips.append("分钟行情请先确认 A 股 Pro 权限和可用周期。")
    if "stock_zh_a_spot_em" in calls:
        tips.append("全市场快照需要标的池权限，可查看 A 股 Starter。")
    if calls.intersection({"stock_hk_hist", "stock_us_hist", "fund_etf_hist_em"}):
        tips.append("港股、美股与 ETF 请分别确认目标市场和品种的权限。")
    return "".join(tips)


def render(parsed, findings, errors):
    template = Template(
        files(__package__).joinpath("report.html").read_text(encoding="utf-8")
    )
    totals = Counter(row.status for row in findings)
    filters = "".join(
        f'<button class="{key}" data-filter="{key}" aria-pressed="{str(key == "all").lower()}">'
        f"<span>{label}</span><strong>{count}</strong></button>"
        for key, label, count in [
            ("all", "全部调用", len(findings)),
            *((key, label, totals[key]) for key, label in LABELS.items()),
        ]
    )
    warning = ""
    if errors:
        items = "".join(f"<li><bdi>{escape(path)}</bdi></li>" for path in errors)
        warning = (
            f'<details class="warning"><summary>{len(errors)} 项未能读取或解析，结果可能不完整</summary>'
            f"请检查访问权限、文件编码和 Python 语法后重新扫描。<ul>{items}</ul></details>"
        )
    message = ""
    if not findings:
        message = (
            "未识别到直接调用。请检查扫描目录、动态调用或封装函数。"
            if parsed
            else "没有成功解析的 Python 文件。请检查目录、文件类型及读取权限。"
        )
    elif not totals["candidate"] and not totals["review"]:
        message = "这些调用暂无适配入口，建议保留现有实现。"
    return template.substitute(
        date=date.today().isoformat(),
        parsed=parsed,
        methods=len({row.call for row in findings}),
        warning=warning,
        message=f'<p class="empty">{message}</p>' if message else "",
        filters=filters,
        rows="\n".join(map(_row, findings)),
        table_hidden="" if findings else "hidden",
        next_hidden="" if totals["candidate"] or totals["review"] else "hidden",
        tips=_tips(findings),
    )
