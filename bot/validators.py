import re


class ValidationError(ValueError):
    """Raised when user input is invalid."""


def validate_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{5,20}", value):
        raise ValidationError("Symbol must be alphanumeric (e.g., BTCUSDT).")
    return value


def validate_side(side: str) -> str:
    value = side.strip().upper()
    if value not in {"BUY", "SELL"}:
        raise ValidationError("Side must be BUY or SELL.")
    return value


def validate_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in {"MARKET", "LIMIT"}:
        raise ValidationError("Order type must be MARKET or LIMIT.")
    return value


def validate_quantity(quantity: float) -> float:
    try:
        value = float(quantity)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Quantity must be a valid number.") from exc

    if value <= 0:
        raise ValidationError("Quantity must be greater than 0.")
    return value


def validate_price(price: float | None, order_type: str) -> float | None:
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            value = float(price)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Price must be a valid number.") from exc
        if value <= 0:
            raise ValidationError("Price must be greater than 0.")
        return value

    return None
