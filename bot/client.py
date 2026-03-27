import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests


class BinanceClientError(Exception):
    """Base exception for Binance client failures."""


class BinanceRequestError(BinanceClientError):
    """Raised for network/request-level failures."""


class BinanceAPIError(BinanceClientError):
    """Raised when Binance API returns an error response."""

    def __init__(self, status_code: int, payload: dict[str, Any]):
        self.status_code = status_code
        self.payload = payload
        code = payload.get("code", "unknown")
        msg = payload.get("msg", "Unknown API error")
        super().__init__(f"Binance API error ({status_code}) [{code}]: {msg}")


class BinanceFuturesTestnetClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: float = 15.0,
    ):
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger(self.__class__.__name__)

    def _sign(self, params: dict[str, Any]) -> str:
        query = urlencode(params, doseq=True)
        return hmac.new(self.api_secret, query.encode("utf-8"), hashlib.sha256).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        method = method.upper()
        path = path if path.startswith("/") else f"/{path}"
        url = f"{self.base_url}{path}"

        final_params = dict(params or {})
        headers = {"X-MBX-APIKEY": self.api_key}

        if signed:
            final_params["timestamp"] = int(time.time() * 1000)
            final_params.setdefault("recvWindow", 5000)
            final_params["signature"] = self._sign(final_params)

        log_params = {k: v for k, v in final_params.items() if k != "signature"}
        self.logger.info("API request | %s %s | params=%s", method, path, log_params)

        request_kwargs: dict[str, Any] = {
            "headers": headers,
            "timeout": self.timeout,
        }
        if method in {"GET", "DELETE"}:
            request_kwargs["params"] = final_params
        else:
            request_kwargs["data"] = final_params

        try:
            response = self.session.request(method, url, **request_kwargs)
        except requests.RequestException as exc:
            self.logger.exception("Network error calling Binance API")
            raise BinanceRequestError(f"Network error: {exc}") from exc

        try:
            payload = response.json()
        except ValueError:
            payload = {"msg": response.text}

        self.logger.info("API response | status=%s | body=%s", response.status_code, payload)

        if response.status_code >= 400:
            self.logger.error("Binance API returned failure: %s", payload)
            raise BinanceAPIError(response.status_code, payload)

        if not isinstance(payload, dict):
            raise BinanceClientError("Unexpected API response format.")

        return payload

    def place_order(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
