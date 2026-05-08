from typing import Any

import pytest

from bot.exceptions import OrderPlacementError
from bot.orders import OrderRequest, OrderService


class FakeOrderClient:
    def __init__(self) -> None:
        self.payload: dict[str, Any] | None = None

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.payload = payload
        return {"status": "NEW", "orderId": 12345, **payload}


def test_market_order_payload() -> None:
    order = OrderRequest.from_raw("BTCUSDT", "BUY", "MARKET", "0.01")

    assert order.to_payload() == {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "quantity": "0.01",
    }


def test_limit_order_payload() -> None:
    order = OrderRequest.from_raw("BTCUSDT", "SELL", "LIMIT", "0.01", price="95000")

    assert order.to_payload() == {
        "symbol": "BTCUSDT",
        "side": "SELL",
        "type": "LIMIT",
        "quantity": "0.01",
        "timeInForce": "GTC",
        "price": "95000",
    }


def test_stop_limit_order_payload_maps_to_binance_stop_type() -> None:
    order = OrderRequest.from_raw(
        "ETHUSDT",
        "BUY",
        "STOP_LIMIT",
        "0.1",
        price="3200",
        stop_price="3190",
    )

    assert order.to_payload() == {
        "symbol": "ETHUSDT",
        "side": "BUY",
        "type": "STOP",
        "quantity": "0.1",
        "timeInForce": "GTC",
        "price": "3200",
        "stopPrice": "3190",
    }


def test_order_service_dry_run_does_not_require_client() -> None:
    service = OrderService()
    order = service.build_order("BTCUSDT", "BUY", "MARKET", "0.01")

    response = service.place_order(order, dry_run=True)

    assert response["dryRun"] is True
    assert response["status"] == "SIMULATED"
    assert response["symbol"] == "BTCUSDT"


def test_order_service_submits_payload_to_client() -> None:
    client = FakeOrderClient()
    service = OrderService(client)
    order = service.build_order("BTCUSDT", "BUY", "LIMIT", "0.01", price="95000")

    response = service.place_order(order)

    assert client.payload is not None
    assert client.payload["type"] == "LIMIT"
    assert response["orderId"] == 12345


def test_live_order_without_client_raises_error() -> None:
    service = OrderService()
    order = service.build_order("BTCUSDT", "BUY", "MARKET", "0.01")

    with pytest.raises(OrderPlacementError):
        service.place_order(order, dry_run=False)
