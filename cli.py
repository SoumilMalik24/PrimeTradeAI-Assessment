#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet (USDT-M)

Usage examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET     --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT      --quantity 0.001 --price 95000
  python cli.py --symbol BTCUSDT --side BUY  --type STOP_LIMIT --quantity 0.001 --price 85000 --stop-price 86000
"""

import argparse
import sys
from dotenv import load_dotenv

# Load .env credentials
load_dotenv()

from bot.logging_config import setup_logging, get_logger
from bot.validators import validate_all
from bot.client import FuturesClient, BinanceClientError, NetworkError
from bot.orders import place_order


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type",
                        help="MARKET, LIMIT, or STOP_LIMIT")
    parser.add_argument("--quantity",   required=True,  help="Order quantity")
    parser.add_argument("--price",      default=None,   help="Limit price (required for LIMIT/STOP_LIMIT)")
    parser.add_argument("--stop-price", default=None,   dest="stop_price",
                        help="Stop trigger price (required for STOP_LIMIT)")
    parser.add_argument("--api-key",    default=None,   help="Binance API key (overrides env var)")
    parser.add_argument("--api-secret", default=None,   help="Binance API secret (overrides env var)")
    parser.add_argument("--log-level",  default="INFO", help="Console log level (default: INFO)")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(level=args.log_level)
    logger = get_logger("cli")

    # Validate command line arguments
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValueError as exc:
        print(f"\n  [ERROR] Validation error: {exc}\n", file=sys.stderr)
        logger.error("Validation error: %s", exc)
        sys.exit(1)

    # Set up the Binance client
    try:
        client = FuturesClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
        )
    except ValueError as exc:
        print(f"\n  [ERROR] Configuration error: {exc}\n", file=sys.stderr)
        logger.error("Client config error: %s", exc)
        sys.exit(1)

    # Execute order placement
    try:
        place_order(client, params)
    except BinanceClientError as exc:
        print(f"\n  [ERROR] API error: {exc}\n", file=sys.stderr)
        logger.error("Order failed (API): %s", exc)
        sys.exit(1)
    except NetworkError as exc:
        print(f"\n  [ERROR] Network error: {exc}\n", file=sys.stderr)
        logger.error("Order failed (network): %s", exc)
        sys.exit(1)
    except Exception as exc:
        print(f"\n  [ERROR] Unexpected error: {exc}\n", file=sys.stderr)
        logger.exception("Unexpected error during order placement.")
        sys.exit(1)


if __name__ == "__main__":
    main()
