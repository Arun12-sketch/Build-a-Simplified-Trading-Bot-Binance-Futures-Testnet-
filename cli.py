import argparse
import os
import sys

from bot.client import BinanceAPIError, BinanceClientError, BinanceFuturesTestnetClient
from bot.logging_config import configure_logging
from bot.orders import build_validated_order_request, place_order
from bot.validators import ValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet (USDT-M) orders from CLI"
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None, help="Limit price (required for LIMIT)")

    parser.add_argument("--api-key", default=None, help="Binance API key (or BINANCE_API_KEY env)")
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (or BINANCE_API_SECRET env)",
    )
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures Testnet base URL",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Log file path",
    )
    return parser


def derive_avg_price(response: dict) -> str | None:
    avg_price = response.get("avgPrice")
    if avg_price and str(avg_price) != "0":
        return str(avg_price)

    executed_qty = response.get("executedQty")
    cum_quote = response.get("cumQuote") or response.get("cumQuoteQty")
    try:
        executed = float(executed_qty)
        quote = float(cum_quote)
        if executed > 0:
            return f"{quote / executed:.8f}"
    except (TypeError, ValueError, ZeroDivisionError):
        return None

    return None


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(args.log_file)

    api_key = args.api_key or os.getenv("BINANCE_API_KEY")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print("❌ Missing API credentials. Set --api-key/--api-secret or env vars.")
        return 2

    try:
        request = build_validated_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        print(f"❌ Input validation error: {exc}")
        return 2

    print("\n=== Order Request Summary ===")
    print(f"Symbol     : {request.symbol}")
    print(f"Side       : {request.side}")
    print(f"Order Type : {request.order_type}")
    print(f"Quantity   : {request.quantity}")
    if request.order_type == "LIMIT":
        print(f"Price      : {request.price}")

    client = BinanceFuturesTestnetClient(
        api_key=api_key,
        api_secret=api_secret,
        base_url=args.base_url,
    )

    try:
        response = place_order(client, request)
    except BinanceAPIError as exc:
        print("\n❌ Order placement failed (API error)")
        print(str(exc))
        return 1
    except BinanceClientError as exc:
        print("\n❌ Order placement failed (client/network error)")
        print(str(exc))
        return 1
    except Exception as exc:  # defensive fallback
        print("\n❌ Unexpected failure")
        print(str(exc))
        return 1

    print("\n=== Order Response Details ===")
    print(f"orderId     : {response.get('orderId')}")
    print(f"status      : {response.get('status')}")
    print(f"executedQty : {response.get('executedQty')}")
    avg_price = derive_avg_price(response)
    if avg_price:
        print(f"avgPrice    : {avg_price}")

    print("\n✅ Order placed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
