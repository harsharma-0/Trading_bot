"""Custom exception hierarchy for the trading bot."""


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when user input or order parameters are invalid."""


class BinanceConnectionError(TradingBotError):
    """Raised when the bot cannot communicate with Binance."""


class OrderPlacementError(TradingBotError):
    """Raised when Binance rejects or fails to place an order."""

