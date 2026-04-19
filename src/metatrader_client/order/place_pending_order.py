from typing import Optional, Union
import MetaTrader5 as mt5
from ..types import TradeRequestActions, OrderType
from .send_order import send_order
from ..client_market import MT5Market
from .calculate_margin import calculate_margin

def place_pending_order(
    connection,
    *,
    type: str,
    symbol: str,
    volume: Union[float, int],
    price: Union[float, int],
    stop_loss: Optional[Union[float, int]] = 0.0,
    take_profit: Optional[Union[float, int]] = 0.0,
):
    """
    Places a pending order on the MetaTrader 5 platform with pre-trade validation.

    Performs automatic pre-trade checks before sending the order:
    1. Validates symbol availability
    2. Determines order type (LIMIT or STOP) based on current price
    3. Calculates required margin
    4. Checks account free margin sufficiency
    5. Validates order parameters via MT5 order_check()

    Args:
        connection: MetaTrader 5 connection object.
        type: The type of order, either 'BUY' or 'SELL'.
        symbol: The trading instrument name (e.g., "EURUSD").
        volume: The trade volume in lots.
        price: The price at which to place the pending order.
        stop_loss: Optional stop loss level.
        take_profit: Optional take profit level.

    Returns:
        A dictionary with the result of the order placement. If successful,
        it contains an order ID. Otherwise, it contains an error message.
    """

    accepted_types = ["BUY", "SELL"]
    if type not in accepted_types:
        return { "error": True, "message": f"Invalid type, should be BUY or SELL.", "data": None }

    market = MT5Market(connection)
    current_price = market.get_symbol_price(symbol_name=symbol)
    if current_price is None:
        return { "error": True, "message": f"Cannot get latest market price for {symbol}", "data": None }

    price = float(price)
    if type == "BUY":
        order_type = "BUY_LIMIT" if current_price["ask"] > price else "BUY_STOP"
    else:
        order_type = "SELL_LIMIT" if current_price["bid"] < price else "SELL_STOP"

    # Pre-trade validation: calculate required margin
    required_margin = calculate_margin(order_type=order_type, symbol=symbol, volume=volume, price=price)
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
    mt5.symbol_select(symbol, True)
    symbol_info = mt5.symbol_info(symbol)
    order_type_obj = OrderType.validate(order_type)
    filling_mask = symbol_info.filling_mode if symbol_info else 4
    selected_filling = mt5.ORDER_FILLING_RETURN
    for flag, enum in {1: mt5.ORDER_FILLING_FOK, 2: mt5.ORDER_FILLING_IOC, 4: mt5.ORDER_FILLING_RETURN}.items():
        if filling_mask & flag:
            selected_filling = enum
            break

    request = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type_obj.value,
        "price": price,
        "type_filling": selected_filling,
    }
    if stop_loss and float(stop_loss) > 0:
        request["sl"] = float(stop_loss)
    if take_profit and float(take_profit) > 0:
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
        action=TradeRequestActions.PENDING,
        order_type=order_type,
        symbol=symbol,
        volume=float(volume),
        price=price,
        stop_loss=float(stop_loss),
        take_profit=float(take_profit),
    )

    if response["success"] is False:
        return { "error": True, "message": response["message"], "data": None }

    return {
        "error": False,
        "message": f"Place pending order {order_type} {symbol} {volume} LOT at {price} success (Order ID: {response['data'].order})",
        "data": response["data"],
    }