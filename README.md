# Simplified Trading Bot (Binance Futures Testnet)

A small Python CLI app to place **USDT-M Futures** orders on Binance Futures Testnet.

## Features

- Place `MARKET` and `LIMIT` orders
- Supports both sides: `BUY` and `SELL`
- CLI input validation for:
  - `symbol`
  - `side`
  - `order type`
  - `quantity`
  - `price` (required for `LIMIT`)
- Clear request/response output
- Structured logging of API requests/responses/errors to file
- Reusable code structure (client layer + command layer)

## Project Structure

- [cli.py](cli.py)
- [bot/client.py](bot/client.py)
- [bot/orders.py](bot/orders.py)
- [bot/validators.py](bot/validators.py)
- [bot/logging_config.py](bot/logging_config.py)
- [requirements.txt](requirements.txt)

## Setup

1. Create and activate a Python 3 virtual environment.
2. Install dependencies:

   pip install -r requirements.txt

3. Create Binance Futures Testnet API credentials.
4. Export credentials:

   export BINANCE_API_KEY="your_testnet_key"
   export BINANCE_API_SECRET="your_testnet_secret"

## Usage

### Market Order

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

### Limit Order

python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000

### Optional Flags

- `--api-key` (overrides `BINANCE_API_KEY` env)
- `--api-secret` (overrides `BINANCE_API_SECRET` env)
- `--base-url` (default: `https://testnet.binancefuture.com`)
- `--log-file` (default: `logs/trading_bot.log`)

## Notes

- This app targets Binance Futures Testnet (`https://testnet.binancefuture.com`) only.
- For `LIMIT` orders, the app sends `timeInForce=GTC`.
- Keep API credentials secure and never commit them.
