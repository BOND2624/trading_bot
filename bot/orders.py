"""Order placement use-cases and response formatting."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import (
    normalize_symbol,
    validate_order_type,
    validate_price_for_order,
    validate_quantity,
    validate_side,
)


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None


def prepare_order_request(
    symbol: str, side: str, order_type: str, quantity: float, price: float | None
) -> OrderRequest:
    normalized_symbol = normalize_symbol(symbol)
    normalized_side = validate_side(side)
    normalized_order_type = validate_order_type(order_type)
    normalized_quantity = validate_quantity(quantity)
    normalized_price = validate_price_for_order(normalized_order_type, price)

    return OrderRequest(
        symbol=normalized_symbol,
        side=normalized_side,
        order_type=normalized_order_type,
        quantity=normalized_quantity,
        price=normalized_price,
    )


def place_order(client: BinanceFuturesClient, request: OrderRequest) -> dict[str, Any]:
    return client.create_order(
        symbol=request.symbol,
        side=request.side,
        order_type=request.order_type,
        quantity=request.quantity,
        price=request.price,
    )


def extract_avg_price(response: dict[str, Any]) -> str:
    avg_price = response.get("avgPrice")
    if avg_price:
        return str(avg_price)

    executed_qty = response.get("executedQty")
    cum_quote = response.get("cumQuote")
    try:
        if executed_qty and cum_quote and float(executed_qty) > 0:
            calculated = float(cum_quote) / float(executed_qty)
            return f"{calculated:.8f}"
    except (ValueError, ZeroDivisionError):
        return "N/A"

    return "N/A"

