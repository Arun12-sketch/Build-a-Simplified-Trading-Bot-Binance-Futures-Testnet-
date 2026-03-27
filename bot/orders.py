from dataclasses import dataclass
from typing import Any

from .client import BinanceFuturesTestnetClient
from .validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None


def build_validated_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> OrderRequest:
    validated_type = validate_order_type(order_type)
    return OrderRequest(
        symbol=validate_symbol(symbol),
        side=validate_side(side),
        order_type=validated_type,
        quantity=validate_quantity(quantity),
        price=validate_price(price, validated_type),
    )


def place_order(client: BinanceFuturesTestnetClient, request: OrderRequest) -> dict[str, Any]:
    params: dict[str, Any] = {
        "symbol": request.symbol,
        "side": request.side,
        "type": request.order_type,
        "quantity": request.quantity,
    }

    if request.order_type == "LIMIT":
        params["timeInForce"] = "GTC"
        params["price"] = request.price

    return client.place_order(params)
