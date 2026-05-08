"""Utility helpers for formatting and presentation."""

from __future__ import annotations

from decimal import Decimal
from typing import Any


ASCII_BANNER = r"""
 ____  _                                  _____      _                      
| __ )(_)_ __   __ _ _ __   ___ ___     |  ___|   _| |_ _   _ _ __ ___ ___
|  _ \| | '_ \ / _` | '_ \ / __/ _ \____| |_ | | | | __| | | | '__/ _ / __|
| |_) | | | | | (_| | | | | (_|  __/____|  _|| |_| | |_| |_| | | |  __\__ \
|____/|_|_| |_|\__,_|_| |_|\___\___|    |_|   \__,_|\__|\__,_|_|  \___|___/
"""


def decimal_to_api_string(value: Decimal) -> str:
    """Format Decimal values without scientific notation for Binance payloads."""

    return format(value.normalize(), "f")


def mask_secret(value: str, visible: int = 4) -> str:
    """Mask an API key while keeping a few edge characters visible."""

    if not value:
        return "<missing>"
    if len(value) <= visible * 2:
        return "*" * len(value)
    return f"{value[:visible]}...{value[-visible:]}"


def compact_response(response: dict[str, Any]) -> dict[str, Any]:
    """Return a stable subset of high-signal Binance response fields."""

    preferred_keys = [
        "symbol",
        "orderId",
        "clientOrderId",
        "side",
        "type",
        "status",
        "price",
        "origQty",
        "executedQty",
        "avgPrice",
        "stopPrice",
        "timeInForce",
        "updateTime",
    ]
    return {key: response[key] for key in preferred_keys if key in response}
