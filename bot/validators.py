"""Validation utilities for CLI inputs."""

from __future__ import annotations


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    cleaned = symbol.strip().upper()
    if not cleaned or len(cleaned) < 6:
        raise ValueError("symbol must be a valid trading pair like BTCUSDT")
    return cleaned


def validate_side(side: str) -> str:
    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValueError("side must be BUY or SELL")
    return normalized


def validate_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValueError("order_type must be MARKET or LIMIT")
    return normalized


def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValueError("quantity must be greater than 0")
    return quantity


def validate_price_for_order(order_type: str, price: float | None) -> float | None:
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("price is required for LIMIT orders")
        if price <= 0:
            raise ValueError("price must be greater than 0 for LIMIT orders")
        return price
    return None

