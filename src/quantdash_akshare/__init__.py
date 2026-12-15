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
