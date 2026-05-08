from decimal import Decimal

import pytest

from bot.exceptions import ValidationError
from bot.validators import (
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    parse_positive_decimal,
    validate_order_inputs,
)


def test_normalize_symbol_accepts_usdt_symbol() -> None:
    assert normalize_symbol("btcusdt") == "BTCUSDT"


@pytest.mark.parametrize("symbol", ["BTC", "BTC-USD", "ETHBTC", ""])
def test_normalize_symbol_rejects_invalid_symbols(symbol: str) -> None:
    with pytest.raises(ValidationError):
        normalize_symbol(symbol)


@pytest.mark.parametrize(("raw", "expected"), [("buy", "BUY"), ("SELL", "SELL")])
def test_normalize_side(raw: str, expected: str) -> None:
    assert normalize_side(raw) == expected


def test_normalize_side_rejects_unknown_value() -> None:
    with pytest.raises(ValidationError):
        normalize_side("HOLD")


@pytest.mark.parametrize(("raw", "expected"), [("market", "MARKET"), ("stop-limit", "STOP_LIMIT")])
def test_normalize_order_type(raw: str, expected: str) -> None:
    assert normalize_order_type(raw) == expected


def test_positive_decimal_parsing() -> None:
    assert parse_positive_decimal("0.01", "Quantity") == Decimal("0.01")


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_positive_decimal_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ValidationError):
        parse_positive_decimal(value, "Quantity")


def test_limit_order_requires_price() -> None:
    with pytest.raises(ValidationError, match="requires --price"):
        validate_order_inputs("BTCUSDT", "BUY", "LIMIT", "0.01")


def test_stop_limit_order_requires_stop_price() -> None:
    with pytest.raises(ValidationError, match="requires --stop-price"):
        validate_order_inputs("BTCUSDT", "SELL", "STOP_LIMIT", "0.01", price="95000")


def test_validate_order_inputs_returns_normalized_values() -> None:
    symbol, side, order_type, quantity, price, stop_price = validate_order_inputs(
        "ethusdt",
        "sell",
        "stop-limit",
        "0.5",
        price="3000",
        stop_price="3050",
    )

    assert symbol == "ETHUSDT"
    assert side == "SELL"
    assert order_type == "STOP_LIMIT"
    assert quantity == Decimal("0.5")
    assert price == Decimal("3000")
    assert stop_price == Decimal("3050")
