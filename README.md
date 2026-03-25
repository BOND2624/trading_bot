# Binance Futures Testnet Trading Bot

Small Python CLI app to place `MARKET` and `LIMIT` orders on Binance Futures Testnet (USDT-M) with clean structure, input validation, logging, and error handling.

## Features

- Place `BUY` and `SELL` orders
- Supports `MARKET` and `LIMIT`
- CLI input validation for symbol, side, order type, quantity, and price
- Enhanced CLI UX with optional interactive prompts and menu selections
- Structured design (client/API layer, order/use-case layer, validators, CLI layer)
- Logs API requests, responses, and errors to `logs/trading_bot.log`

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  README.md
  requirements.txt
```

## Setup

1. Create and activate a virtual environment
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in project root:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

4. Ensure your credentials are from Binance Futures Testnet:
- Base URL: `https://testnet.binancefuture.com`

## Run Examples

### MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.002
```

### LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.002 --price 90000
```

### Interactive mode (better UX)

```bash
python cli.py --interactive
```

This mode asks for inputs step by step with menu-based side/order type selection, then shows a final `y/n` confirmation before placing the order.

## Output

The CLI prints:
- order request summary
- order response details (`orderId`, `status`, `executedQty`, `avgPrice` if available)
- success/failure message

## Logging

- Log file path: `logs/trading_bot.log`
- Includes request payloads, API responses, and errors

## Assumptions

- You are using Binance **USDT-M Futures Testnet** credentials
- Symbol and quantity follow Binance exchange rules (lot size, min qty, precision)
- Internet connectivity is available when placing orders

