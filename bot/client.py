"""Binance Futures Testnet client implementation."""

from __future__ import annotations

import os

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

# Load config from .env file
load_dotenv()

from .logging_config import get_logger

logger = get_logger("client")

TESTNET_FUTURES_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """API exceptions returned by Binance."""


class NetworkError(Exception):
    """Network failure and timeout exceptions."""


def _build_client(api_key: str, api_secret: str) -> Client:
    client = Client(api_key=api_key, api_secret=api_secret, testnet=True)
    # Force using testnet URL
    client.FUTURES_URL = TESTNET_FUTURES_URL + "/fapi"
    return client


class FuturesClient:
    """Wrapper client to interface with Binance Futures API."""

    def __init__(self, api_key: str | None = None, api_secret: str | None = None):
        key = api_key or os.environ.get("BINANCE_API_KEY", "")
        secret = api_secret or os.environ.get("BINANCE_API_SECRET", "")
        if not key or not secret:
            raise ValueError(
                "API key and secret are required. "
                "Set BINANCE_API_KEY and BINANCE_API_SECRET env vars, "
                "or pass them explicitly."
            )
        logger.debug("Initialising Binance Futures Testnet client.")
        self._client = _build_client(key, secret)

    # Helper methods

    def _call(self, fn, **kwargs):
        """Executes client requests and handles potential API/network exceptions."""
        logger.debug("API request | method=%s | params=%s", fn.__name__, kwargs)
        try:
            response = fn(**kwargs)
            logger.debug("API response | method=%s | response=%s", fn.__name__, response)
            return response
        except BinanceAPIException as exc:
            logger.error(
                "API error | method=%s | status=%s | code=%s | msg=%s",
                fn.__name__, exc.status_code, exc.code, exc.message,
            )
            raise BinanceClientError(
                f"Binance API error {exc.code}: {exc.message}"
            ) from exc
        except BinanceRequestException as exc:
            logger.error("Network error | method=%s | msg=%s", fn.__name__, exc.message)
            raise NetworkError(f"Network error: {exc.message}") from exc
        except Exception as exc:
            logger.error("Unexpected error | method=%s | error=%s", fn.__name__, exc)
            raise

    # API methods

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        return self._call(
            self._client.futures_create_order,
            symbol=symbol,
            side=side,
            type=Client.FUTURE_ORDER_TYPE_MARKET,
            quantity=quantity,
        )

    def place_limit_order(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> dict:
        return self._call(
            self._client.futures_create_order,
            symbol=symbol,
            side=side,
            type=Client.FUTURE_ORDER_TYPE_LIMIT,
            timeInForce=Client.TIME_IN_FORCE_GTC,
            quantity=quantity,
            price=price,
        )

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
    ) -> dict:
        return self._call(
            self._client.futures_create_order,
            symbol=symbol,
            side=side,
            type="STOP",          # STOP type behaves as Stop-Limit on Futures
            timeInForce=Client.TIME_IN_FORCE_GTC,
            quantity=quantity,
            price=price,
            stopPrice=stop_price,
        )
