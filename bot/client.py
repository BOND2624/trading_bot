"""Low-level Binance Futures Testnet client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests


class BinanceClientError(Exception):
    """Raised when Binance request fails."""


class BinanceFuturesClient:
    """Minimal signed REST client for Binance Futures USDT-M Testnet."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 10,
        logger: logging.Logger | None = None,
    ) -> None:
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger or logging.getLogger("trading_bot")

        if not self.api_key or not self.api_secret:
            raise ValueError("API key and API secret are required")

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _send_signed_request(
        self, method: str, endpoint: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        payload = {**params, "timestamp": int(time.time() * 1000), "recvWindow": 5000}
        payload["signature"] = self._sign(payload)

        headers = {"X-MBX-APIKEY": self.api_key}

        self.logger.info(
            "API request | method=%s | endpoint=%s | payload=%s",
            method,
            endpoint,
            payload,
        )

        try:
            response = requests.request(
                method=method.upper(),
                url=url,
                headers=headers,
                params=payload,
                timeout=self.timeout,
            )
            response_data = response.json()
        except requests.RequestException as exc:
            self.logger.exception("Network error during Binance API request")
            raise BinanceClientError(f"Network error: {exc}") from exc
        except ValueError as exc:
            self.logger.exception("Failed to parse Binance API JSON response")
            raise BinanceClientError("Invalid JSON response from Binance API") from exc

        self.logger.info(
            "API response | status_code=%s | body=%s",
            response.status_code,
            response_data,
        )

        if response.status_code >= 400:
            error_msg = response_data.get("msg", "Unknown Binance API error")
            raise BinanceClientError(
                f"Binance API error (HTTP {response.status_code}): {error_msg}"
            )

        return response_data

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }
        if order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = price

        return self._send_signed_request("POST", "/fapi/v1/order", params)

