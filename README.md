# Trading Bot — Binance Futures Testnet (USDT-M)

A clean, structured Python CLI for placing orders on Binance Futures Testnet.

## Features

- MARKET, LIMIT, and STOP_LIMIT orders
- BUY and SELL sides
- Structured logging to file (`logs/trading_bot.log`) + console
- Input validation with clear error messages
- Typed exception handling (API errors vs network errors vs bad input)

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance API wrapper (FuturesClient)
    orders.py          # Order dispatch + output formatting
    validators.py      # Pure input validation functions
    logging_config.py  # File + console logging setup
  cli.py               # CLI entry point (argparse)
  requirements.txt
  logs/
    trading_bot.log    # Written at runtime
```

## Setup

**1. Clone / unzip and enter the project:**
```bash
cd trading_bot
```

**2. Create a virtual environment (recommended):**
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

**3. Install dependencies:**
```bash
pip install -r requirements.txt
```

**4. Set your Binance Futures Testnet API credentials:**

Register at https://testnet.binancefuture.com and generate an API key.

Create a `.env` file in the root directory (a template has been created for you) and populate it with your credentials:

```env
BINANCE_API_KEY="your_testnet_api_key"
BINANCE_API_SECRET="your_testnet_api_secret"
```

Alternatively, you can still export them directly or pass them inline via `--api-key` / `--api-secret` flags.

## How to Run

### MARKET order
```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### LIMIT order
```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 97000
```

### STOP_LIMIT order (bonus)
```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type STOP_LIMIT \
  --quantity 0.001 \
  --price 85000 \
  --stop-price 86000
```

### Override log level
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

## Example Output

```
────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────
  Order ID   : 3278419502
  Status     : FILLED
  Exec Qty   : 0.001
  Avg Price  : 94812.30
  Client OID : x-testnet-abc123
────────────────────────────────────────────────────
  ✓ Order placed successfully.
────────────────────────────────────────────────────
```

## Assumptions

- Only USDT-M Futures Testnet is targeted (`https://testnet.binancefuture.com`).
- Quantity precision is passed as-is; Binance enforces `LOT_SIZE` filter server-side.
- `TIME_IN_FORCE` for LIMIT and STOP_LIMIT orders is `GTC` (Good Till Cancelled).
- API credentials are loaded from environment variables by default; `--api-key` / `--api-secret` flags override them.
- The bonus order type implemented is **STOP_LIMIT** (maps to `type=STOP` on Binance Futures).
