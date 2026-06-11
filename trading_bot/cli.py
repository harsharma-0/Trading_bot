"""Command-line interface for the Binance Futures Testnet trading bot."""

import argparse
from dataclasses import dataclass
from decimal import Decimal
import logging
import sys
from typing import Optional, Protocol

from bot.exceptions import (
    BinanceConnectionError,
    OrderPlacementError,
    TradingBotError,
    ValidationError,
)
from bot.logging_config import setup_logging
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CliOrderRequest:
    """Validated CLI order request values."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Optional[Decimal] = None


class DisplayOrderResponse(Protocol):
    """Order response fields used by the CLI output."""

    order_id: str
    status: str
    executed_qty: str
    average_price: str


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet."
    )
    parser.add_argument("--symbol", help="Trading pair symbol, for example BTCUSDT.")
    parser.add_argument("--side", help="Order side: BUY or SELL.")
    parser.add_argument(
        "--order-type",
        dest="order_type",
        help="Order type: MARKET or LIMIT.",
    )
    parser.add_argument("--quantity", help="Order quantity, for example 0.001.")
    parser.add_argument("--price", help="Limit order price. Required for LIMIT orders.")
    return parser.parse_args(argv)


def prompt_for_missing_args(args: argparse.Namespace) -> argparse.Namespace:
    """Prompt interactively for required values that were not supplied."""
    if not args.symbol:
        args.symbol = input("Enter Symbol: ").strip()
    if not args.side:
        args.side = input("Enter Side (BUY/SELL): ").strip()
    if not args.order_type:
        args.order_type = input("Enter Order Type (MARKET/LIMIT): ").strip()
    if not args.quantity:
        args.quantity = input("Enter Quantity: ").strip()

    order_type = (args.order_type or "").strip().upper()
    if order_type == "LIMIT" and not args.price:
        args.price = input("Enter Price: ").strip()

    return args


def build_order_request(args: argparse.Namespace) -> CliOrderRequest:
    """Build a validated order request from parsed CLI arguments."""
    order_type = validate_order_type(args.order_type)
    return CliOrderRequest(
        symbol=validate_symbol(args.symbol),
        side=validate_side(args.side),
        order_type=order_type,
        quantity=validate_quantity(args.quantity),
        price=validate_price(args.price, required=order_type == "LIMIT"),
    )


def print_order_request(request: CliOrderRequest) -> None:
    """Print a clean order request summary."""
    print("====================================")
    print("ORDER REQUEST")
    print("=============")
    print()
    print(f"Symbol: {request.symbol}")
    print(f"Side: {request.side}")
    print(f"Type: {request.order_type}")
    print(f"Quantity: {request.quantity}")
    if request.price is not None:
        print(f"Price: {request.price}")
    print()


def print_order_response(response: DisplayOrderResponse) -> None:
    """Print formatted order response details."""
    print("====================================")
    print("ORDER RESPONSE")
    print("==============")
    print()
    print(f"Order ID: {response.order_id}")
    print(f"Status: {response.status}")
    print(f"Executed Qty: {response.executed_qty}")
    print(f"Average Price: {response.average_price}")
    print()
    print("SUCCESS: Order placed successfully")


def main(argv: Optional[list[str]] = None) -> int:
    """Run the CLI application."""
    args = parse_args(argv)
    setup_logging()

    try:
        args = prompt_for_missing_args(args)
        request = build_order_request(args)
        print_order_request(request)

        from bot.client import BinanceClient
        from bot.orders import OrderService

        client = BinanceClient()
        service = OrderService(client)
        response = service.place_order(
            symbol=request.symbol,
            side=request.side,
            order_type=request.order_type,
            quantity=request.quantity,
            price=request.price,
        )
        print_order_response(response)
        return 0
    except ValidationError as exc:
        logger.exception("Invalid CLI input.")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except BinanceConnectionError as exc:
        logger.exception("Binance connection failure.")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3
    except OrderPlacementError as exc:
        logger.exception("Order placement failure.")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 4
    except TradingBotError as exc:
        logger.exception("Trading bot error.")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 5
    except ModuleNotFoundError as exc:
        logger.exception("Missing Python dependency.")
        print(
            f"ERROR: Missing dependency '{exc.name}'. Run: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 6
    except KeyboardInterrupt:
        logger.warning("User interrupted CLI execution.")
        print("ERROR: Operation cancelled by user.", file=sys.stderr)
        return 130
    except Exception:
        logger.exception("Unexpected application error.")
        print("ERROR: Unexpected error. See logs for details.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
