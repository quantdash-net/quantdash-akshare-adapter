"""Test through the official SDK's K-line request method without any network."""

from types import SimpleNamespace
from unittest import TestCase, mock

from quantdash_akshare import stock_zh_a_hist_em

try:
    from quantdash.resources.klines import Klines
    from quantdash._exceptions import AuthenticationError
except ImportError:
    Klines = None
    AuthenticationError = None


class TestOfficialSdkContract(TestCase):
    def setUp(self):
        if Klines is None:
            self.skipTest("optional SDK not installed")
        self.transport = mock.Mock()
        self.client = SimpleNamespace(klines=Klines(self.transport))

    def test_actual_sdk_builds_expected_request(self):
        self.transport.get.return_value = {
            "data": {
                "timestamp": [1704182400000],  # 2024-01-02 16:00 in Shanghai
                "open": [11], "close": [12], "high": [12], "low": [10],
            }
        }
        result = stock_zh_a_hist_em(
            "000001", start_date="20240102", end_date="20240102", client=self.client,
        )
        self.assertEqual(result["股票代码"].tolist(), ["000001"])
        self.assertEqual(result["日期"].dt.strftime("%Y%m%d").tolist(), ["20240102"])
        self.transport.get.assert_called_once()
        path, = self.transport.get.call_args.args
        self.assertEqual(path, "/v1/klines")
        params = self.transport.get.call_args.kwargs["params"]
        self.assertEqual(params, {
            "symbol": "000001.SZ", "period": "1d", "count": 366,
            "start_time": 1704124800000, "end_time": 1704211199999,
            "adjust": "none",
        })

    def test_actual_sdk_error_class_reports_status_without_details(self):
        secret = "Never echo this simulated content"
        self.transport.get.side_effect = AuthenticationError(
            secret, code="INVALID_KEY", status_code=401, details={"body": secret},
        )
        from quantdash_akshare import RequestError
        with self.assertRaises(RequestError) as result:
            stock_zh_a_hist_em(
                "000001", start_date="20240102", end_date="20240102",
                client=self.client,
            )
        self.assertIn("HTTP 401", str(result.exception))
        self.assertNotIn(secret, str(result.exception))
