"""Input validation helpers for order requests."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re

from bot.exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def normalize_symbol(symbol: str) -> str:
    """Return a normalized Binance symbol after format validation."""

    cleaned = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(cleaned):
        raise ValidationError(
            "Symbol must be 5-20 uppercase letters/numbers, for example BTCUSDT or ETHUSDT."
        )
    if not cleaned.endswith("USDT"):
        raise ValidationError("This bot targets USDT-M Futures symbols, for example BTCUSDT.")
    return cleaned


def normalize_side(side: str) -> str:
    """Validate and normalize order side."""

    cleaned = side.strip().upper()
    if cleaned not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return cleaned


def normalize_order_type(order_type: str) -> str:
    """Validate and normalize order type."""

    cleaned = order_type.strip().upper().replace("-", "_")
    if cleaned not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET, LIMIT, or STOP_LIMIT.")
    return cleaned


def parse_positive_decimal(value: str | float | int | Decimal, field_name: str) -> Decimal:
    """Parse a strictly positive decimal value."""

    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return parsed


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float | int | Decimal,
    price: str | float | int | Decimal | None = None,
    stop_price: str | float | int | Decimal | None = None,
) -> tuple[str, str, str, Decimal, Decimal | None, Decimal | None]:
    """Validate all order inputs and return normalized domain values."""

    normalized_symbol = normalize_symbol(symbol)
    normalized_side = normalize_side(side)
    normalized_type = normalize_order_type(order_type)
    parsed_quantity = parse_positive_decimal(quantity, "Quantity")

    parsed_price: Decimal | None = None
    parsed_stop_price: Decimal | None = None

    if normalized_type in {"LIMIT", "STOP_LIMIT"}:
        if price is None:
            raise ValidationError(f"{normalized_type} orders require --price.")
        parsed_price = parse_positive_decimal(price, "Price")
    elif price is not None:
        parsed_price = parse_positive_decimal(price, "Price")

    if normalized_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValidationError("STOP_LIMIT orders require --stop-price.")
        parsed_stop_price = parse_positive_decimal(stop_price, "Stop price")
    elif stop_price is not None:
        parsed_stop_price = parse_positive_decimal(stop_price, "Stop price")

    return (
        normalized_symbol,
        normalized_side,
        normalized_type,
        parsed_quantity,
        parsed_price,
        parsed_stop_price,
    )
