"""Order request models and order placement service."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Protocol
import logging

from bot.exceptions import OrderPlacementError
from bot.utils import decimal_to_api_string
from bot.validators import validate_order_inputs


logger = logging.getLogger(__name__)


class OrderClient(Protocol):
    """Protocol for clients able to submit Binance order payloads."""

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Submit an order payload and return the API response."""


@dataclass(frozen=True)
class OrderRequest:
    """Validated order request for Binance Futures."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None
    stop_price: Decimal | None = None
    time_in_force: str = "GTC"

    @classmethod
    def from_raw(
        cls,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float | int | Decimal,
        price: str | float | int | Decimal | None = None,
        stop_price: str | float | int | Decimal | None = None,
    ) -> "OrderRequest":
        """Create an order request from untrusted CLI input."""

        (
            normalized_symbol,
            normalized_side,
            normalized_type,
            parsed_quantity,
            parsed_price,
            parsed_stop_price,
        ) = validate_order_inputs(symbol, side, order_type, quantity, price, stop_price)

        return cls(
            symbol=normalized_symbol,
            side=normalized_side,
            order_type=normalized_type,
            quantity=parsed_quantity,
            price=parsed_price,
            stop_price=parsed_stop_price,
        )

    def to_payload(self) -> dict[str, Any]:
        """Convert the domain request into a Binance Futures API payload."""

        payload: dict[str, Any] = {
            "symbol": self.symbol,
            "side": self.side,
            "type": "STOP" if self.order_type == "STOP_LIMIT" else self.order_type,
            "quantity": decimal_to_api_string(self.quantity),
        }

        if self.order_type in {"LIMIT", "STOP_LIMIT"}:
            if self.price is None:
                raise OrderPlacementError("Limit-style orders require a price.")
            payload["timeInForce"] = self.time_in_force
            payload["price"] = decimal_to_api_string(self.price)

        if self.order_type == "STOP_LIMIT":
            if self.stop_price is None:
                raise OrderPlacementError("STOP_LIMIT orders require a stop price.")
            payload["stopPrice"] = decimal_to_api_string(self.stop_price)

        return payload


class OrderService:
    """Application service for dry-run and live order placement."""

    def __init__(self, client: OrderClient | None = None) -> None:
        self.client = client

    def build_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float | int | Decimal,
        price: str | float | int | Decimal | None = None,
        stop_price: str | float | int | Decimal | None = None,
    ) -> OrderRequest:
        """Validate raw input and create an order request."""

        order = OrderRequest.from_raw(symbol, side, order_type, quantity, price, stop_price)
        logger.info("Validated order request: %s", order)
        return order

    def place_order(self, order: OrderRequest, dry_run: bool = False) -> dict[str, Any]:
        """Place an order or return a simulated dry-run response."""

        payload = order.to_payload()
        if dry_run:
            logger.info("Dry-run order request: %s", payload)
            return {
                "dryRun": True,
                "status": "SIMULATED",
                "message": "Dry run enabled; order was not sent to Binance.",
                **payload,
            }

        if self.client is None:
            raise OrderPlacementError("A Binance client is required for live order placement.")

        return self.client.place_order(payload)
