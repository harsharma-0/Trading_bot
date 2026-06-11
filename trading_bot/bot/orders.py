"""Order placement service for Binance Futures Testnet."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import logging
from typing import Any, Dict, Optional

from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.client import BinanceClient
from bot.exceptions import BinanceConnectionError, OrderPlacementError, ValidationError
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class OrderRequest:
    """Validated order request values."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Optional[Decimal] = None


@dataclass(frozen=True)
class OrderResponse:
    """Structured order response returned by the order service."""

    order_id: str
    symbol: str
    status: str
    side: str
    order_type: str
    orig_qty: str
    executed_qty: str
    average_price: str
    raw_response: Dict[str, Any]


class OrderService:
    """Business logic for validating and placing futures orders."""

    def __init__(self, client: BinanceClient) -> None:
        """Create an order service using a Binance client wrapper."""
        self.client = client

    def place_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: object,
        price: Optional[object] = None,
    ) -> OrderResponse:
        """Validate and place a MARKET or LIMIT futures order."""
        request = self.validate_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        if request.order_type == "MARKET":
            return self.place_market_order(request)
        return self.place_limit_order(request)

    def validate_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: object,
        price: Optional[object] = None,
    ) -> OrderRequest:
        """Validate user-supplied order parameters."""
        try:
            normalized_order_type = validate_order_type(order_type)
            return OrderRequest(
                symbol=validate_symbol(symbol),
                side=validate_side(side),
                order_type=normalized_order_type,
                quantity=validate_quantity(quantity),
                price=validate_price(
                    price,
                    required=normalized_order_type == "LIMIT",
                ),
            )
        except ValidationError:
            logger.exception("Validation failed for order request.")
            raise

    def place_market_order(self, request: OrderRequest) -> OrderResponse:
        """Place a MARKET order on Binance Futures Testnet."""
        params = {
            "symbol": request.symbol,
            "side": request.side,
            "type": "MARKET",
            "quantity": _decimal_to_plain_string(request.quantity),
            "newOrderRespType": "RESULT",
        }
        return self._submit_order(params)

    def place_limit_order(self, request: OrderRequest) -> OrderResponse:
        """Place a LIMIT order on Binance Futures Testnet."""
        if request.price is None:
            raise ValidationError("Price is required for LIMIT orders.")

        params = {
            "symbol": request.symbol,
            "side": request.side,
            "type": "LIMIT",
            "timeInForce": "GTC",
            "quantity": _decimal_to_plain_string(request.quantity),
            "price": _decimal_to_plain_string(request.price),
            "newOrderRespType": "RESULT",
        }
        return self._submit_order(params)

    def _submit_order(self, params: Dict[str, Any]) -> OrderResponse:
        try:
            response = self.client.create_order(**params)
            return _format_order_response(response)
        except BinanceConnectionError:
            logger.exception("Connection error while placing order.")
            raise
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.exception("Order placement failed with Binance error.")
            raise OrderPlacementError(_format_binance_error(exc)) from exc
        except Exception as exc:
            logger.exception("Unexpected error while placing order.")
            raise OrderPlacementError("Unexpected error while placing order.") from exc


def _format_order_response(response: Dict[str, Any]) -> OrderResponse:
    executed_qty = str(response.get("executedQty", "0"))
    return OrderResponse(
        order_id=str(response.get("orderId", "N/A")),
        symbol=str(response.get("symbol", "N/A")),
        status=str(response.get("status", "UNKNOWN")),
        side=str(response.get("side", "N/A")),
        order_type=str(response.get("type", "N/A")),
        orig_qty=str(response.get("origQty", response.get("origQuantity", "N/A"))),
        executed_qty=executed_qty,
        average_price=_extract_average_price(response, executed_qty),
        raw_response=response,
    )


def _extract_average_price(response: Dict[str, Any], executed_qty: str) -> str:
    average_price = response.get("avgPrice")
    if average_price not in (None, "", "0", "0.0", "0.00000"):
        return str(average_price)

    cumulative_quote = response.get("cumQuote")
    if cumulative_quote is None:
        return str(average_price or "0")

    try:
        qty = Decimal(str(executed_qty))
        quote = Decimal(str(cumulative_quote))
        if qty > 0:
            return _decimal_to_plain_string(quote / qty)
    except (InvalidOperation, ZeroDivisionError):
        logger.debug("Unable to calculate average price from response.", exc_info=True)

    return str(average_price or "0")


def _format_binance_error(exc: BinanceAPIException) -> str:
    code = getattr(exc, "code", None)
    message = getattr(exc, "message", str(exc))
    if code is None:
        return f"Binance error: {message}"
    return f"Binance error {code}: {message}"


def _decimal_to_plain_string(value: Decimal) -> str:
    return format(value.normalize(), "f")

