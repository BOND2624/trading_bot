"""CLI entry point for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any

from dotenv import load_dotenv

from bot.client import BinanceClientError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import extract_avg_price, place_order, prepare_order_request


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet."
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run guided prompt mode with menu-style inputs",
    )
    parser.add_argument("--symbol", help="Trading pair e.g. BTCUSDT")
    parser.add_argument("--side", help="BUY or SELL")
    parser.add_argument("--order-type", help="MARKET or LIMIT")
    parser.add_argument(
        "--quantity", type=float, help="Order quantity (must be > 0)"
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Limit order price (required for LIMIT orders)",
    )
    return parser


def _prompt_required_text(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def _prompt_menu(prompt: str, options: dict[str, str]) -> str:
    while True:
        print(prompt)
        for key, label in options.items():
            print(f"  {key}) {label}")
        selected = input("Choose an option: ").strip()
        if selected in options:
            return options[selected]
        print("Invalid selection. Please choose one of the listed numbers.")


def _prompt_positive_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a numeric value, e.g. 0.002")
            continue
        if value <= 0:
            print("Value must be greater than 0.")
            continue
        return value


def _prompt_confirmation() -> bool:
    while True:
        choice = input("\nConfirm and place this order? (y/n): ").strip().lower()
        if choice in {"y", "yes"}:
            return True
        if choice in {"n", "no"}:
            return False
        print("Please type 'y' for yes or 'n' for no.")


def _interactive_inputs() -> dict[str, Any]:
    print("\nInteractive mode: enter order details.")
    symbol = _prompt_required_text("Symbol (e.g. BTCUSDT): ").upper()
    side = _prompt_menu("Select side:", {"1": "BUY", "2": "SELL"})
    order_type = _prompt_menu("Select order type:", {"1": "MARKET", "2": "LIMIT"})
    quantity = _prompt_positive_float("Quantity (e.g. 0.002): ")

    price = None
    if order_type == "LIMIT":
        price = _prompt_positive_float("Limit price (e.g. 90000): ")

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
    }


def _cli_inputs(parser: argparse.ArgumentParser, args: argparse.Namespace) -> dict[str, Any]:
    required_in_non_interactive = [
        ("symbol", args.symbol),
        ("side", args.side),
        ("order_type", args.order_type),
        ("quantity", args.quantity),
    ]
    missing = [name for name, value in required_in_non_interactive if value is None]
    if missing:
        parser.error(
            "Missing required arguments in non-interactive mode: "
            + ", ".join(missing)
            + ". Use --interactive for guided prompts."
        )

    return {
        "symbol": args.symbol,
        "side": args.side,
        "order_type": args.order_type,
        "quantity": args.quantity,
        "price": args.price,
    }


def main() -> int:
    load_dotenv()
    logger = setup_logging()
    parser = build_parser()
    args = parser.parse_args()

    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")

    if args.interactive:
        input_data = _interactive_inputs()
    else:
        input_data = _cli_inputs(parser, args)

    try:
        order_request = prepare_order_request(**input_data)
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"Invalid input: {exc}")
        return 1

    try:
        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            logger=logger,
        )
    except ValueError as exc:
        logger.error("Configuration error: %s", exc)
        print("Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET.")
        return 1

    print("Order request summary:")
    print(f"  Symbol     : {order_request.symbol}")
    print(f"  Side       : {order_request.side}")
    print(f"  Order Type : {order_request.order_type}")
    print(f"  Quantity   : {order_request.quantity}")
    if order_request.order_type == "LIMIT":
        print(f"  Price      : {order_request.price}")

    if args.interactive and not _prompt_confirmation():
        logger.info("User cancelled order in interactive mode")
        print("\nOrder cancelled by user.")
        return 0

    try:
        response = place_order(client, order_request)
    except BinanceClientError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\nOrder failed: {exc}")
        return 1
    except Exception as exc:  # pragma: no cover
        logger.exception("Unexpected error while placing order")
        print(f"\nUnexpected failure: {exc}")
        return 1

    print("\nOrder response details:")
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    print(f"  Avg Price    : {extract_avg_price(response)}")
    print("\nOrder placed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

