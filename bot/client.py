"""Binance Futures Testnet client layer."""

from __future__ import annotations

from typing import Any
import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
import requests

from bot.config import Settings
from bot.exceptions import AuthenticationError, BinanceClientError, NetworkError


logger = logging.getLogger(__name__)


class BinanceFuturesClient:
    """Thin wrapper around python-binance for USDT-M Futures Testnet."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = Client(
            api_key=settings.api_key,
            api_secret=settings.api_secret,
            testnet=True,
            requests_params={"timeout": settings.request_timeout_seconds},
        )
        self._client.FUTURES_URL = settings.futures_testnet_url

    def ping(self) -> bool:
        """Check whether the Binance Futures Testnet API is reachable."""

        try:
            logger.debug("Pinging Binance Futures Testnet.")
            self._client.futures_ping()
            return True
        except BinanceAPIException as exc:
            logger.exception("Binance API ping failed: %s", exc)
            raise self._map_api_exception(exc) from exc
        except (BinanceRequestException, requests.RequestException, TimeoutError) as exc:
            logger.exception("Network ping failed: %s", exc)
            raise NetworkError("Unable to reach Binance Futures Testnet.") from exc

    def account_status(self) -> dict[str, Any]:
        """Fetch account information as a credential and connectivity check."""

        try:
            logger.debug("Fetching futures account status.")
            return self._client.futures_account()
        except BinanceAPIException as exc:
            logger.exception("Binance account status failed: %s", exc)
            raise self._map_api_exception(exc) from exc
        except (BinanceRequestException, requests.RequestException, TimeoutError) as exc:
            logger.exception("Network account status failed: %s", exc)
            raise NetworkError("Network failure while checking account status.") from exc

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Submit a Futures order payload to Binance."""

        try:
            logger.info("Submitting order request: %s", payload)
            response = self._client.futures_create_order(**payload)
            logger.info("Order response: %s", response)
            return response
        except BinanceAPIException as exc:
            logger.exception("Binance order rejected: %s", exc)
            raise self._map_api_exception(exc) from exc
        except (BinanceRequestException, requests.RequestException, TimeoutError) as exc:
            logger.exception("Network order failure: %s", exc)
            raise NetworkError("Network failure while placing order.") from exc

    @staticmethod
    def _map_api_exception(exc: BinanceAPIException) -> BinanceClientError:
        """Map python-binance API exceptions to domain exceptions."""

        message = getattr(exc, "message", str(exc))
        code = getattr(exc, "code", None)
        if code in {-2014, -2015}:
            return AuthenticationError(f"Authentication failed: {message}")
        return BinanceClientError(f"Binance API error {code}: {message}")
