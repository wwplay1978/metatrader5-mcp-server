"""
MetaTrader 5 order operations module.

This module handles trade execution, modification, and management.
"""

from pandas import DataFrame
from typing import Optional, Union

from .order import get_all_positions, get_positions_by_symbol, get_positions_by_currency, get_positions_by_id
from .order import get_all_pending_orders, get_pending_orders_by_symbol, get_pending_orders_by_currency, get_pending_orders_by_id
from .order import place_market_order, place_pending_order, modify_position, modify_pending_order
from .order import close_position, close_all_positions, close_all_positions_by_symbol, close_all_profitable_positions, close_all_losing_positions
from .order import cancel_pending_order, cancel_all_pending_orders, cancel_pending_orders_by_symbol
from .order import calculate_margin, calculate_profit


class MT5Order:
    """
    Handles MetaTrader 5 order operations.
    Provides methods to execute, modify, and manage trading orders.
    """


    def __init__(self, connection):
        self._connection = connection
    

    def get_all_positions(self) -> DataFrame:
        return get_all_positions(self._connection)


    def get_positions_by_symbol(self, symbol: str) -> DataFrame:
        return get_positions_by_symbol(self._connection, symbol)


    def get_positions_by_currency(self, currency: str) -> DataFrame:
        return get_positions_by_currency(self._connection, currency)


    def get_positions_by_id(self, id: Union[int, str]) -> DataFrame:
        return get_positions_by_id(self._connection, id)


    def get_all_pending_orders(self) -> DataFrame:
        return get_all_pending_orders(self._connection)


    def get_pending_orders_by_symbol(self, symbol: str) -> DataFrame:
        return get_pending_orders_by_symbol(self._connection, symbol)


    def get_pending_orders_by_currency(self, currency: str) -> DataFrame:
        return get_pending_orders_by_currency(self._connection, currency)


    def get_pending_orders_by_id(self, id: Union[int, str]) -> DataFrame:
        return get_pending_orders_by_id(self._connection, id)


    def place_market_order(self, *, type: str, symbol: str, volume: Union[float, int]):
        return place_market_order(self._connection, type=type, symbol=symbol, volume=volume)
    
    
    def place_pending_order(self, *, type: str, symbol: str, volume: Union[float, int], price: Union[float, int], stop_loss: Optional[Union[float, int]] = 0.0, take_profit: Optional[Union[float, int]] = 0.0):
        return place_pending_order(self._connection, type=type, symbol=symbol, volume=volume, price=price, stop_loss=stop_loss, take_profit=take_profit)


    def modify_position(self, id: Union[str, int], *, stop_loss: Optional[Union[int, float]] = None, take_profit: Optional[Union[int, float]] = None):
        return modify_position(self._connection, id, stop_loss=stop_loss, take_profit=take_profit)


    def modify_pending_order(self, *, id: Union[int, str], price: Optional[Union[int, float]] = None, stop_loss: Optional[Union[int, float]] = None, take_profit: Optional[Union[int, float]] = None):
        return modify_pending_order(self._connection, id=id, price=price, stop_loss=stop_loss, take_profit=take_profit)


    def close_position(self, id: Union[str, int]):
        return close_position(self._connection, id)


    def cancel_pending_order(self, id: Union[int, str]):
        return cancel_pending_order(self._connection, id)


    def close_all_positions(self):
        return close_all_positions(self._connection)


    def close_all_positions_by_symbol(self, symbol: str):
        return close_all_positions_by_symbol(self._connection, symbol)


    def close_all_profitable_positions(self):
        return close_all_profitable_positions(self._connection)

    def close_all_losing_positions(self):
        return close_all_losing_positions(self._connection)


    def cancel_all_pending_orders(self):
        return cancel_all_pending_orders(self._connection)

        
    def cancel_pending_orders_by_symbol(self, symbol: str):
        return cancel_pending_orders_by_symbol(self._connection, symbol)

    def calculate_margin(self, *, order_type: Union[str, int], symbol: str, volume: float, price: float) -> Optional[float]:
        return calculate_margin(order_type=order_type, symbol=symbol, volume=volume, price=price)

    def calculate_profit(self, *, order_type: Union[str, int], symbol: str, volume: float, price_open: float, price_close: float) -> Optional[float]:
        return calculate_profit(order_type=order_type, symbol=symbol, volume=volume, price_open=price_open, price_close=price_close)

    def order_check(self, *, symbol: str, volume: float, order_type: Union[str, int], price: float, stop_loss: Optional[float] = None, take_profit: Optional[float] = None) -> dict:
        import MetaTrader5 as mt5
        from .types import OrderType, TradeRequestActions, OrderFilling
        from .client_market import MT5Market

        order_type_obj = OrderType.validate(order_type)
        market = MT5Market(self._connection)

        if len(market.get_symbols(symbol)) == 0:
            return {"error": True, "message": "Invalid symbol", "data": None}

        mt5.symbol_select(symbol, True)
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            return {"error": True, "message": f"Failed to get symbol info for {symbol}", "data": None}

        filling_mask = symbol_info.filling_mode
        selected_filling = mt5.ORDER_FILLING_RETURN
        for flag, enum in {1: mt5.ORDER_FILLING_FOK, 2: mt5.ORDER_FILLING_IOC, 4: mt5.ORDER_FILLING_RETURN}.items():
            if filling_mask & flag:
                selected_filling = enum
                break

        action = TradeRequestActions.DEAL if order_type_obj in [OrderType.BUY, OrderType.SELL] else TradeRequestActions.PENDING

        request = {
            "action": action.value,
            "symbol": symbol,
            "volume": float(volume),
            "type": order_type_obj.value,
            "price": float(price),
            "type_filling": selected_filling,
        }
        if stop_loss is not None:
            request["sl"] = float(stop_loss)
        if take_profit is not None:
            request["tp"] = float(take_profit)

        result = mt5.order_check(request)
        if result is None:
            error_code, error_msg = mt5.last_error()
            return {"error": True, "message": f"MT5 error {error_code}: {error_msg}", "data": None}

        result_dict = result._asdict()
        if hasattr(result_dict.get("request"), "_asdict"):
            result_dict["request"] = result_dict["request"]._asdict()

        if result_dict.get("retcode") != 0:
            return {"error": True, "message": result_dict.get("comment", "Order check failed"), "data": result_dict}

        return {"error": False, "message": "Order check passed", "data": result_dict}