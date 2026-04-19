from typing import Union, Optional
import MetaTrader5 as mt5
from ..types import TradeRequestActions, OrderType
from .send_order import send_order
from .calculate_margin import calculate_margin

def place_market_order(connection, *, type: str, symbol: str, volume: Union[float, int], stop_loss: Optional[float] = 0.0, take_profit: Optional[float] = 0.0):
    """
    Places a market order for a specified financial instrument with pre-trade validation.

    This function performs automatic pre-trade checks before sending the order:
    1. Validates symbol availability
    2. Calculates required margin
    3. Checks account free margin sufficiency
    4. Validates order parameters via MT5 order_check()

    Args:
        connection: The MetaTrader 5 connection object.
        type: The type of market order, either "BUY" or "SELL".
        symbol: The trading instrument symbol (e.g., "EURUSD").
        volume: The volume of the trade operation in lots.
        stop_loss: Stop loss price (optional).
        take_profit: Take profit price (optional).

    Returns:
        dict: A dictionary containing the result of the order operation. Includes an error flag,
              a message detailing the success or failure, and the data from the response.
    """

    type = type.upper()

    if type not in ["BUY", "SELL"]:
        return { "error": True, "message": f"Invalid type, should be BUY or SELL.", "data": None }

    # Pre-trade validation: check symbol
    mt5.symbol_select(symbol, True)
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        return { "error": True, "message": f"Symbol {symbol} not found or unavailable", "data": None }

    # Get current price for order_check
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return { "error": True, "message": f"Failed to get current price for {symbol}", "data": None }

    price = tick.ask if type == "BUY" else tick.bid

    # Pre-trade validation: calculate required margin
    required_margin = calculate_margin(order_type=type, symbol=symbol, volume=volume, price=price)
    if required_margin is None:
        return { "error": True, "message": "Failed to calculate required margin", "data": None }

    # Pre-trade validation: check free margin
    account_info = mt5.account_info()
    if account_info is None:
        return { "error": True, "message": "Failed to get account info", "data": None }

    if account_info.margin_free < required_margin:
        return {
            "error": True,
            "message": f"Insufficient margin: required {required_margin:.2f}, available {account_info.margin_free:.2f}",
            "data": {
                "required_margin": required_margin,
                "free_margin": account_info.margin_free,
                "balance": account_info.balance
            }
        }

    # Pre-trade validation: order_check
    order_type_obj = OrderType.validate(type)
    filling_mask = symbol_info.filling_mode
    selected_filling = mt5.ORDER_FILLING_RETURN
    for flag, enum in {1: mt5.ORDER_FILLING_FOK, 2: mt5.ORDER_FILLING_IOC, 4: mt5.ORDER_FILLING_RETURN}.items():
        if filling_mask & flag:
            selected_filling = enum
            break

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type_obj.value,
        "price": price,
        "type_filling": selected_filling,
    }
    if stop_loss and stop_loss > 0:
        request["sl"] = float(stop_loss)
    if take_profit and take_profit > 0:
        request["tp"] = float(take_profit)

    check_result = mt5.order_check(request)
    if check_result is None:
        error_code, error_msg = mt5.last_error()
        return { "error": True, "message": f"Order check failed: MT5 error {error_code}: {error_msg}", "data": None }

    if check_result.retcode != 0:
        return {
            "error": True,
            "message": f"Order validation failed: {check_result.comment}",
            "data": {
                "retcode": check_result.retcode,
                "comment": check_result.comment,
                "balance": check_result.balance,
                "equity": check_result.equity,
                "margin": check_result.margin,
                "margin_free": check_result.margin_free
            }
        }

    # All pre-trade checks passed, send the order
    response = send_order(
        connection,
        action=TradeRequestActions.DEAL,
        order_type=type,
        symbol=symbol,
        volume=volume,
        stop_loss=stop_loss,
        take_profit=take_profit,
    )

    if response["success"] is False:
        return { "error": True, "message": response["message"], "data": None }

    data = response["data"]

    if data is None:
        return {
            "error": False,
            "message": "Market order success.",
            "data": response
        }

    return {
        "error": False,
        "message": f"{type} {data.request.symbol} {data.volume} LOT at {data.price} success (Position ID: {data.order})",
        "data": data
    }