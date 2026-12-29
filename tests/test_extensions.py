import unittest, tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import MagicMock
import pandas as pd
import quantdash_akshare as a
from quantdash_akshare.cli import scan


class Extended(unittest.TestCase):
    def test_calls(self):
        c = MagicMock()
        c.klines.get.side_effect = lambda s, **kw: pd.DataFrame(
            [
                dict(
                    timestamp=kw["start_time"],
                    open=2,
                    high=3,
                    low=1,
                    close=2,
                    amount=500,
                    volume=200,
                )
            ]
        )
        end = date.today() - timedelta(days=2)
        start = end - timedelta(days=95)
        for f, s in [
            (a.history, "600519"),
            (a.stock_us_hist, "AAPL"),
            (a.stock_hk_hist, "00700"),
            (a.fund_etf_hist_em, "510300"),
        ]:
            d = f(s, start, end, adjust="hfq", client=c, volume_divisor=100)
            self.assertEqual(len(d), 2)
            self.assertEqual(d.成交量.iloc[0], 2)
            self.assertEqual(a.compare_frames(d, d).收盘差.sum(), 0)
        d = a.stock_zh_a_hist_min_em("600519", end, end, adjust="qfq", client=c)
        self.assertIn("时间", d)
        self.assertEqual(c.klines.get.call_args.kwargs["adjust"], "forward")
        c.quotes.get.return_value = pd.DataFrame(
            [dict(symbol="000001.SZ", last_price=10)]
        )
        self.assertEqual(a.stock_zh_a_spot_em(client=c).代码.iloc[0], "000001")
        with self.assertRaises(ValueError):
            a.history("600519", end - timedelta(days=370), end, client=c)

    def test_older_daily_and_minute_limits(self):
        c = MagicMock()
        c.klines.get.side_effect = lambda s, **kw: pd.DataFrame([dict(
            timestamp=kw["start_time"], open=2, high=3, low=1, close=2,
            amount=500, volume=200,
        )])
        bars = a.history("600519", "20240101", "20241231", client=c)
        self.assertEqual(len(bars), 5)
        c.reset_mock()
        with self.assertRaisesRegex(ValueError, "366"):
            a.history("600519", "20240101", "20250101", client=c)
        with self.assertRaisesRegex(ValueError, "365"):
            a.stock_zh_a_hist_min_em("600519", "20241202", "20241206", client=c)
        c.klines.get.assert_not_called()

    def test_scan(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "example.py"
            p.write_text(
                "import akshare as x\nfrom akshare import stock_us_hist as y\nx.stock_zh_a_hist()\ny()\nraise Exception()"
            )
            self.assertEqual(
                [z["target"] for z in scan(p)], ["history", "stock_us_hist"]
            )
