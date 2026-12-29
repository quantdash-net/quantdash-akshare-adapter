import ast
import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from quantdash_akshare.analysis import MAPPING, assess


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        today = datetime.now(ZoneInfo("Asia/Shanghai")).date()
        self.start = (today - timedelta(days=30)).strftime("%Y%m%d")
        self.end = (today - timedelta(days=2)).isoformat()
        self.dates = f"start_date='{self.start}', end_date='{self.end}'"

    def check(self, expression, expected, hint):
        node = ast.parse(expression, mode="eval").body
        status, reason = assess(node.func.attr, node)
        self.assertEqual(status, expected, reason)
        self.assertIn(hint, reason)
        for value in ("600519", self.start, self.end, "private_marker"):
            self.assertNotIn(value, reason)

    def test_history_candidates(self):
        self.assertEqual(len(MAPPING), 7)
        self.assertEqual(MAPPING["stock_zh_a_hist_em"], "history")
        self.check(
            f"ak.stock_zh_a_hist(symbol='600519', {self.dates})", "candidate", "日线"
        )
        for adj in ("qfq", "hfq"):
            self.check(
                f"ak.stock_zh_a_hist_em('000001', 'daily', '{self.start}', '{self.end}', '{adj}')",
                "candidate",
                "复权",
            )

    def test_old_short_daily_range_is_not_a_minute_window(self):
        args = "'600519', start_date='20241202', end_date='20241206'"
        self.check(f"ak.stock_zh_a_hist({args})", "candidate", "日线")
        self.check(f"ak.stock_zh_a_hist_min_em({args})", "review", "365")

    def test_unknown_calls(self):
        self.check("ak.stock_zh_a_hist_tx(private_marker())", "keep", "腾讯")
        self.check("ak.private_marker(**params)", "keep", "保留")

    def test_history_needs_review(self):
        for args, hint in (
            ("'600519'", "起止日期"),
            (f"600519, {self.dates}", "代码"),
            (f"'000001.SH', {self.dates}", "代码"),
            (f"'600519', 'weekly', {self.dates}", "周线"),
            (f"'600519', period='monthly', {self.dates}", "月线"),
            (f"'600519', adjust='private_marker', {self.dates}", "复权"),
            ("'600519', start_date='20250229', end_date='20250301'", "有效"),
            ("'600519', start_date='20230101', end_date='20240102'", "366"),
            (f"'600519', start_date='{self.end}', end_date='{self.start}'", "顺序"),
            (f"'600519', start_date='{self.start}', end_date='20990101'", "未来"),
            (f"private_marker(), {self.dates}", "运行时"),
            ("'600519', start_date=private_marker, end_date=other", "运行时"),
            ("*private_marker", "参数"),
            ("'600519', **private_marker", "参数"),
            (f"'600519', symbol='private_marker', {self.dates}", "参数"),
            (f"'600519', private_marker=True, {self.dates}", "参数"),
        ):
            with self.subTest(args=args):
                self.check(f"ak.stock_zh_a_hist({args})", "review", hint)

    def test_minute_order_and_snapshot(self):
        for period in ("1", "5", "15", "30", "60"):
            self.check(
                f"ak.stock_zh_a_hist_min_em('600519', '{self.end} 09:30:00', "
                f"'{self.end} 15:00:00', '{period}', '')",
                "review",
                "分钟线权限",
            )
        self.check(
            f"ak.stock_zh_a_hist_min_em('600519', {self.dates}, period=5)",
            "review",
            "字符串",
        )
        self.check("ak.stock_zh_a_spot_em()", "review", "快照权限")
        self.check("ak.stock_zh_a_spot_em(private_marker)", "review", "额外参数")

    def test_market_specific_formats_and_permissions(self):
        for call, symbol, hint in (
            ("stock_us_hist", "105.AAPL", "前缀"),
            ("stock_us_hist", "AAPL", "权限"),
            ("stock_hk_hist", "700", "前导零"),
            ("stock_hk_hist", "00700", "权限"),
            ("fund_etf_hist_em", "600519", "后缀"),
            ("fund_etf_hist_em", "510300", "权限"),
        ):
            with self.subTest(call=call, symbol=symbol):
                self.check(
                    f"ak.{call}('{symbol}', 'daily', {self.dates})", "review", hint
                )
