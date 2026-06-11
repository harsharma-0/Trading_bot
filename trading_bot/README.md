# Python Binance Futures Trading Bot

## Project Overview

This project is a clean, modular Python trading bot that places orders on the Binance USDT-M Futures Testnet using the official `python-binance` library.

The bot supports MARKET and LIMIT orders for BUY and SELL sides, validates user input before any API call, logs operational details, and exposes a friendly command-line interface.

## Features

- Binance USDT-M Futures Testnet integration
- MARKET and LIMIT order support
- BUY and SELL side support
- CLI input with `argparse`
- Interactive prompts when required CLI values are missing
- Environment-based API key management
- Structured order service layer
- Custom exception hierarchy
- Rotating file logs
- User-friendly error messages without raw tracebacks

## Installation

```bash
cd trading_bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Setup

Copy the example environment file and add your Binance Futures Testnet credentials:

```bash
copy .env.example .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

## Binance Testnet Configuration

This bot connects to:

```text
https://testnet.binancefuture.com
```

Use Binance Futures Testnet API credentials, not production Binance credentials. The client wrapper configures the futures API path used by `python-binance` for USDT-M Futures Testnet requests.

## Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `BINANCE_API_KEY` | Yes | Binance Futures Testnet API key |
| `BINANCE_API_SECRET` | Yes | Binance Futures Testnet API secret |

## Usage Examples

### MARKET BUY Example

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### MARKET SELL Example

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type MARKET --quantity 0.001
```

### LIMIT BUY Example

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.001 --price 90000
```

### LIMIT SELL Example

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 120000
```

If any required value is missing, the CLI prompts interactively:

```text
Enter Symbol: BTCUSDT
Enter Side (BUY/SELL): BUY
Enter Order Type (MARKET/LIMIT): MARKET
Enter Quantity: 0.001
```

## Logging

Logs are written to:

```text
logs/trading_bot.log
```

The logger uses `RotatingFileHandler` with:

- Maximum file size: 5 MB
- Backups retained: 3
- Timestamp, log level, module name, and message

The application logs API requests, API responses, validation failures, exceptions, and network failures.

## Error Handling

The application handles:

- Invalid CLI input
- Missing API keys
- Binance API errors
- Network and request failures
- Unexpected exceptions

Users see clean error messages. Full exception details are written to the log file.

## Assumptions

- The user has valid Binance Futures Testnet API credentials.
- Orders are placed on USDT-M Futures Testnet only.
- LIMIT orders use `GTC` time in force.
- The bot submits orders directly after printing the request summary.
- Quantity and price precision must satisfy Binance symbol rules. Binance returns a clear API error if the exchange rejects precision or notional size.

## Project Structure

```text
trading_bot/
│
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── orders.py
│   ├── validators.py
│   ├── logging_config.py
│   └── exceptions.py
│
├── logs/
│
├── cli.py
├── .env.example
├── requirements.txt
├── README.md
└── .gitignore
```

