"""Input validation helpers for trading orders."""

from decimal import Decimal, InvalidOperation
import re
from typing import Optional

from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{3,30}$")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a Binance futures symbol."""
    normalized = (symbol or "").strip().upper()
    if not normalized:
        raise ValidationError("Symbol is required.")
    if not SYMBOL_PATTERN.fullmatch(normalized):
        raise ValidationError(
            "Symbol must contain only letters and numbers, for example BTCUSDT."
        )
    return normalized


def validate_side(side: str) -> str:
    """Validate and normalize an order side."""
    normalized = (side or "").strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return normalized


def validate_order_type(order_type: str) -> str:
    """Validate and normalize an order type."""
    normalized = (order_type or "").strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET or LIMIT.")
    return normalized


def validate_quantity(quantity: object) -> Decimal:
    """Validate that quantity is a positive decimal value."""
    value = _to_decimal(quantity, "Quantity")
    if value <= 0:
        raise ValidationError("Quantity must be greater than 0.")
    return value


def validate_price(price: Optional[object], *, required: bool = False) -> Optional[Decimal]:
    """Validate that price is a positive decimal value when provided."""
    if price is None or str(price).strip() == "":
        if required:
            raise ValidationError("Price is required for LIMIT orders.")
        return None

    value = _to_decimal(price, "Price")
    if value <= 0:
        raise ValidationError("Price must be greater than 0.")
    return value


def _to_decimal(value: object, field_name: str) -> Decimal:
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, AttributeError):
        raise ValidationError(f"{field_name} must be a valid number.") from None

