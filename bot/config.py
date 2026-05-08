"""Application configuration loaded from environment variables."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

from bot.exceptions import ConfigurationError


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG_FILE = PROJECT_ROOT / "logs" / "trading_bot.log"
BINANCE_FUTURES_TESTNET_URL = "https://testnet.binancefuture.com/fapi"


@dataclass(frozen=True)
class Settings:
    """Runtime settings for Binance Futures Testnet access."""

    api_key: str
    api_secret: str
    futures_testnet_url: str = BINANCE_FUTURES_TESTNET_URL
    request_timeout_seconds: int = 15
    log_file: Path = DEFAULT_LOG_FILE
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from `.env` and process environment variables."""

        load_dotenv(PROJECT_ROOT / ".env")

        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        timeout_raw = os.getenv("REQUEST_TIMEOUT_SECONDS", "15").strip()
        log_file = Path(os.getenv("LOG_FILE", str(DEFAULT_LOG_FILE))).expanduser()
        log_level = os.getenv("LOG_LEVEL", "INFO").strip().upper()
        testnet_url = os.getenv("BINANCE_FUTURES_TESTNET_URL", BINANCE_FUTURES_TESTNET_URL).strip()

        try:
            timeout = int(timeout_raw)
        except ValueError as exc:
            raise ConfigurationError("REQUEST_TIMEOUT_SECONDS must be an integer.") from exc

        if timeout <= 0:
            raise ConfigurationError("REQUEST_TIMEOUT_SECONDS must be greater than zero.")

        return cls(
            api_key=api_key,
            api_secret=api_secret,
            futures_testnet_url=testnet_url,
            request_timeout_seconds=timeout,
            log_file=log_file,
            log_level=log_level,
        )

    def validate_credentials(self) -> None:
        """Ensure API credentials are present before live API operations."""

        if not self.api_key or not self.api_secret:
            raise ConfigurationError(
                "Missing Binance credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET in .env."
            )
