"""Handles order routing and console output formatting."""

from __future__ import annotations

from .client import FuturesClient
from .logging_config import get_logger

logger = get_logger("orders")


# Console print formatting utilities

def _format_summary(params: dict) -> str:
    lines = [
        "=" * 52,
        "  ORDER REQUEST SUMMARY",
        "=" * 52,
        f"  Symbol     : {params['symbol']}",
        f"  Side       : {params['side']}",
        f"  Type       : {params['order_type']}",
        f"  Quantity   : {params['quantity']}",
    ]
    if params.get("price"):
        lines.append(f"  Price      : {params['price']}")
    if params.get("stop_price"):
        lines.append(f"  Stop Price : {params['stop_price']}")
    lines.append("=" * 52)
    return "\n".join(lines)


def _format_response(resp: dict) -> str:
    avg_price = resp.get("avgPrice") or resp.get("price") or "N/A"
    lines = [
        "  ORDER RESPONSE",
        "=" * 52,
        f"  Order ID   : {resp.get('orderId', 'N/A')}",
        f"  Status     : {resp.get('status', 'N/A')}",
        f"  Exec Qty   : {resp.get('executedQty', 'N/A')}",
        f"  Avg Price  : {avg_price}",
        f"  Client OID : {resp.get('clientOrderId', 'N/A')}",
        "=" * 52,
    ]
    return "\n".join(lines)


# Core order execution logic

def place_order(client: FuturesClient, params: dict) -> dict:
    """Sends the order to the correct API endpoint based on order type."""
    symbol = params["symbol"]
    side = params["side"]
    qty = params["quantity"]
    order_type = params["order_type"]

    logger.info(
        "Placing order | symbol=%s | side=%s | type=%s | qty=%s",
        symbol, side, order_type, qty,
    )

    print(_format_summary(params))

    if order_type == "MARKET":
        response = client.place_market_order(symbol, side, qty)

    elif order_type == "LIMIT":
        response = client.place_limit_order(symbol, side, qty, params["price"])

    elif order_type == "STOP_LIMIT":
        response = client.place_stop_limit_order(
            symbol, side, qty, params["price"], params["stop_price"]
        )
    else:
        raise ValueError(f"Unsupported order type: {order_type}")

    logger.info(
        "Order placed | orderId=%s | status=%s | executedQty=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
    )

    print(_format_response(response))
    print("  [SUCCESS] Order placed successfully.")
    print("=" * 52)

    return response
