"""Selected AKShare-style daily functions backed by the QuantDash SDK."""

from .daily import (
    AdapterError,
    DataContractError,
    RequestError,
    stock_zh_a_hist,
    stock_zh_a_hist_em,
)

__all__ = [
    "AdapterError",
    "DataContractError",
    "RequestError",
    "stock_zh_a_hist",
    "stock_zh_a_hist_em",
]

from .extended import (
    history,
    stock_zh_a_hist_min_em,
    fund_etf_hist_em,
    stock_hk_hist,
    stock_us_hist,
    stock_zh_a_spot_em,
    compare_frames,
)

__all__ += [
    "history",
    "stock_zh_a_hist_min_em",
    "fund_etf_hist_em",
    "stock_hk_hist",
    "stock_us_hist",
    "stock_zh_a_spot_em",
    "compare_frames",
]
