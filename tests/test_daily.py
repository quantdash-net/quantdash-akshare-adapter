from datetime import datetime
from types import SimpleNamespace
from unittest import TestCase, mock
from zoneinfo import ZoneInfo

import pandas as pd

from quantdash_akshare import (
    DataContractError, RequestError, stock_zh_a_hist, stock_zh_a_hist_em,
)
from quantdash_akshare.compare import compare_daily

SH = ZoneInfo("Asia/Shanghai")


def stamp(day, hour=0):
    return int(datetime(2024, 1, day, hour, tzinfo=SH).timestamp() * 1000)


def compact(timestamps=None):
    return {
        "timestamp": [stamp(3), stamp(2)] if timestamps is None else timestamps,
        "open": [11.0, 10.0], "close": ["11.2", "10.2"],
        "high": [12, 11], "low": [9, 8],
    }


def get(raw):
    return SimpleNamespace(klines=SimpleNamespace(get=mock.Mock(return_value=raw)))


def daily(client, **kwargs):
    request = dict(symbol="000001", start_date="20240102", end_date="20240103")
    request.update(kwargs)
    return stock_zh_a_hist_em(client=client, **request)


class OfflineDaily(TestCase):
    def test_call_and_market_timezone_are_explicit(self):
        client = get(compact())
        data = daily(client)
        client.klines.get.assert_called_once_with(
            "000001.SZ", period="1d", count=366, start_time=stamp(2),
            end_time=stamp(4) - 1, adjust="none", to_dataframe=False,
        )
        self.assertEqual(data.columns.tolist(), ["日期", "股票代码", "开盘", "收盘", "最高", "最低"])
        self.assertEqual(data["日期"].dt.strftime("%Y-%m-%d").tolist(), ["2024-01-02", "2024-01-03"])
        self.assertEqual(data["股票代码"].tolist(), ["000001", "000001"])
        self.assertEqual(data["收盘"].tolist(), [10.2, 11.2])
        self.assertEqual(str(data["日期"].dtype), "datetime64[ns]")
        self.assertEqual(str(data["收盘"].dtype), "float64")

    def test_old_name_resolves_to_same_function(self):
        self.assertIs(stock_zh_a_hist_em, stock_zh_a_hist)

    def test_markets_and_symbol_prefixes(self):
        for symbol, expected in [("600519", "600519.SH"), ("300750.sz", "300750.SZ"), ("920799", "920799.BJ")]:
            with self.subTest(symbol=symbol):
                client = get(compact())
                self.assertTrue(daily(client, symbol=symbol)["股票代码"].eq(symbol[:6]).all())
                self.assertEqual(client.klines.get.call_args.args[0], expected)

    def test_unsupported_symbol_rejected_before_request(self):
        for symbol in [1, "600519.SZ", "510300", "830799", "00700.HK", "600519 ", "AAPL.US"]:
            with self.subTest(symbol=symbol):
                client = get(compact())
                with self.assertRaises(ValueError):
                    daily(client, symbol=symbol)
                client.klines.get.assert_not_called()

    def test_unsupported_period_and_adjustment_rejected(self):
        for params in [{"period": "1d"}, {"period": "weekly"}, {"adjust": "qfq"}, {"adjust": "hfq"}, {"adjust": None}]:
            with self.subTest(params=params):
                client = get(compact())
                with self.assertRaises(ValueError):
                    daily(client, **params)
                client.klines.get.assert_not_called()

    def test_none_is_an_explicit_unadjusted_alias(self):
        client = get(compact())
        daily(client, adjust="none")
        self.assertEqual(client.klines.get.call_args.kwargs["adjust"], "none")

    def test_invalid_window_rejected_before_request(self):
        params = [
            {"start_date": None}, {"start_date": "2024-01-02"}, {"start_date": "20240230"},
            {"start_date": 20240102}, {"end_date": "20240101"}, {"end_date": "20260103"},
            {"start_date": "00010901"}, {"end_date": "21991230"},
        ]
        for item in params:
            with self.subTest(item=item):
                client = get(compact())
                with self.assertRaises(ValueError):
                    daily(client, **item)
                client.klines.get.assert_not_called()

    def test_filtering_uses_shanghai_calendar_not_utc(self):
        raw = compact([stamp(4), stamp(2)])
        actual = daily(get(raw))
        self.assertEqual(actual["收盘"].tolist(), [10.2])

    def test_duplicate_day_is_contract_failure(self):
        with self.assertRaisesRegex(DataContractError, "重复"):
            daily(get(compact([stamp(2), stamp(2, 15)])))

    def test_weekend_bar_is_contract_failure(self):
        with self.assertRaisesRegex(DataContractError, "周末"):
            daily(get(compact([stamp(6), stamp(2)])), end_date="20240106")

    def test_schema_failures_are_not_empty(self):
        cases = [None, {}, {"timestamp": [], "open": []}, dict(compact(), close=[11])]
        for response in cases:
            with self.subTest(response=response):
                with self.assertRaises(DataContractError):
                    daily(get(response))

    def test_expected_empty_frame_is_typed(self):
        columns = {key: [] for key in compact()}
        frame = daily(get(columns))
        self.assertTrue(frame.empty)
        self.assertEqual(str(frame["日期"].dtype), "datetime64[ns]")
        self.assertEqual(str(frame["开盘"].dtype), "float64")

    def test_malformed_timestamps_fail(self):
        for invalid in [stamp(3) // 1000, "1704124800000", True, float("nan"), 10**35]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(DataContractError):
                    daily(get(compact([invalid, stamp(2)])))

    def test_nonfinite_nonpositive_and_broken_ohlc_fail(self):
        for invalid in [False, None, "NaN", float("inf"), "zero", 0, -1, 14]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(DataContractError):
                    daily(get(dict(compact(), close=[invalid, 10])))

    def test_upstream_status_is_sanitized_and_no_retry(self):
        for status in [400, 401, 403, 404, 429, 500]:
            with self.subTest(status=status):
                err = RuntimeError("DO-NOT-PRINT raw request")
                err.status_code = status
                client = get(None)
                client.klines.get.side_effect = err
                with self.assertRaisesRegex(RequestError, str(status)) as error:
                    daily(client)
                self.assertNotIn("DO-NOT-PRINT", str(error.exception))
                self.assertTrue(error.exception.__suppress_context__)
                self.assertEqual(client.klines.get.call_count, 1)

    def test_sdk_contract_error_does_not_expose_raw_payload(self):
        client = get(None)
        client.klines.get.side_effect = KeyError("DO-NOT-PRINT raw response")
        with self.assertRaises(DataContractError) as error:
            daily(client)
        self.assertNotIn("DO-NOT-PRINT", str(error.exception))

    def test_owned_client_is_closed_on_success_and_failure(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                client = get(compact())
                client.close = mock.Mock()
                if fail:
                    client.klines.get.side_effect = TimeoutError("masked")
                with mock.patch("quantdash_akshare.daily._new_client", return_value=client):
                    if fail:
                        with self.assertRaisesRegex(RequestError, "超时"):
                            daily(None)
                    else:
                        daily(None)
                client.close.assert_called_once()

    def test_missing_key_fails_without_import_or_network(self):
        with mock.patch.dict("os.environ", {"QUANTDASH_API_KEY": ""}):
            with self.assertRaisesRegex(RequestError, "未配置"):
                daily(None)

    def test_count_cap_is_not_silently_accepted(self):
        capped = {key: [value[0]] * 366 for key, value in compact().items()}
        with self.assertRaisesRegex(DataContractError, "上限"):
            daily(get(capped))


class OfflineComparison(TestCase):
    def fixture(self):
        dates = pd.bdate_range("2024-01-02", periods=25)
        price = list(range(100, 125))
        data = dict.fromkeys(["开盘", "收盘", "最高", "最低"], price)
        return pd.DataFrame(dict(data, 日期=dates))

    def test_same_script_yields_identical_20_day_average(self):
        original = self.fixture()
        record = compare_daily(original, original)
        self.assertEqual(record.matched, 25)
        self.assertEqual(record.compared_ma20, 6)
        self.assertEqual(record.max_ohlc_difference, 0)
        self.assertEqual(record.max_ma20_difference, 0)

    def test_flags_date_gaps_first_difference_and_ma(self):
        original = self.fixture()
        changed = original.drop(index=5).copy()
        changed.loc[2, "收盘"] += 1
        record = compare_daily(changed, original)
        self.assertEqual(record.only_akshare, 1)
        self.assertEqual(record.only_adapter, 0)
        self.assertEqual(record.first_ohlc_difference, "2024-01-04")
        self.assertGreater(record.max_ma20_difference, 0)

    def test_one_full_price_tick_is_a_difference(self):
        original = self.fixture()
        changed = original.astype({"收盘": float})
        changed.loc[0, "收盘"] += 0.01
        record = compare_daily(changed, original)
        self.assertEqual(record.first_ohlc_difference, "2024-01-02")

    def test_empty_or_malformed_comparison_fails(self):
        original = self.fixture()
        for other in [original.iloc[0:0], original.drop(columns=["收盘"]),
                      pd.concat([original, original.iloc[0:1]], ignore_index=True)]:
            with self.assertRaises(ValueError):
                compare_daily(original, other)
