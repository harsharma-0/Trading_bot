"""Binance Futures Testnet client wrapper."""

from dataclasses import dataclass
import logging
import os
from typing import Any, Dict, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

from bot.exceptions import BinanceConnectionError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class BinanceClientConfig:
    """Configuration for connecting to Binance USDT-M Futures Testnet."""

    base_url: str = "https://testnet.binancefuture.com"
    futures_api_path: str = "/fapi"
    request_timeout_seconds: int = 10

    @property
    def futures_url(self) -> str:
        """Return the python-binance futures API base URL."""
        return f"{self.base_url.rstrip('/')}{self.futures_api_path}"


class BinanceClient:
    """Thin wrapper around the official python-binance Client."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        config: Optional[BinanceClientConfig] = None,
    ) -> None:
        """Initialize a Binance Futures Testnet client from environment variables."""
        load_dotenv()
        self.config = config or BinanceClientConfig()
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            logger.error("Missing Binance API credentials in environment variables.")
            raise BinanceConnectionError(
                "Missing API keys. Set BINANCE_API_KEY and BINANCE_API_SECRET."
            )

        try:
            self._client = Client(
                self.api_key,
                self.api_secret,
                testnet=True,
                requests_params={"timeout": self.config.request_timeout_seconds},
            )
            self._client.FUTURES_URL = self.config.futures_url
            logger.info(
                "Initialized Binance Futures Testnet client using base URL: %s",
                self.config.base_url,
            )
        except Exception as exc:
            logger.exception("Failed to initialize Binance client.")
            raise BinanceConnectionError("Failed to initialize Binance client.") from exc

    def create_order(self, **params: Any) -> Dict[str, Any]:
        """Create an order on Binance USDT-M Futures Testnet."""
        logger.info("API request: futures_create_order params=%s", _safe_params(params))
        try:
            response = self._client.futures_create_order(**params)
            logger.info("API response: futures_create_order response=%s", response)
            return response
        except BinanceRequestException as exc:
            logger.exception("Network/request failure while placing Binance order.")
            raise BinanceConnectionError(
                "Network error while communicating with Binance."
            ) from exc
        except BinanceAPIException:
            logger.exception("Binance API rejected the order request.")
            raise

    def ping(self) -> Dict[str, Any]:
        """Ping Binance Futures Testnet."""
        logger.info("API request: futures_ping")
        try:
            response = self._client.futures_ping()
            logger.info("API response: futures_ping response=%s", response)
            return response
        except BinanceRequestException as exc:
            logger.exception("Network/request failure while pinging Binance.")
            raise BinanceConnectionError(
                "Network error while communicating with Binance."
            ) from exc

    def get_server_time(self) -> Dict[str, Any]:
        """Return Binance Futures Testnet server time."""
        logger.info("API request: futures_time")
        try:
            response = self._client.futures_time()
            logger.info("API response: futures_time response=%s", response)
            return response
        except BinanceRequestException as exc:
            logger.exception("Network/request failure while getting server time.")
            raise BinanceConnectionError(
                "Network error while communicating with Binance."
            ) from exc


def _safe_params(params: Dict[str, Any]) -> Dict[str, Any]:
    return {key: value for key, value in params.items() if "secret" not in key.lower()}

