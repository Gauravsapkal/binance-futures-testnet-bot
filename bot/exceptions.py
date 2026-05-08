"""Custom exception hierarchy for the trading bot."""

from __future__ import annotations


class TradingBotError(Exception):
    """Base exception for all bot-specific failures."""


class ConfigurationError(TradingBotError):
    """Raised when required runtime configuration is missing or invalid."""


class ValidationError(TradingBotError):
    """Raised when CLI or domain input validation fails."""


class BinanceClientError(TradingBotError):
    """Raised when Binance API communication fails."""


class AuthenticationError(BinanceClientError):
    """Raised when Binance API credentials are rejected or missing."""


class NetworkError(BinanceClientError):
    """Raised for network, timeout, or connectivity failures."""


class OrderPlacementError(TradingBotError):
    """Raised when an order cannot be built or submitted."""
