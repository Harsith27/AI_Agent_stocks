from tools.stock_price import get_stock_price
from tools.fundamentals import get_stock_fundamentals
from tools.compare_stocks import compare_stocks

from utils.formatter import (
    format_price,
    format_fundamentals,
    format_compare
)


def route_request(intent_data):
    intent = intent_data.get("intent", "unknown")
    symbols = intent_data.get("symbols", [])

    if intent in ("price", "fundamentals") and not symbols:
        return {
            "json": {"error": "No symbol detected"},
            "text": "I could not detect a stock symbol. Please try again with a ticker like AAPL."
        }

    if intent == "compare" and len(symbols) < 2:
        return {
            "json": {"error": "Need at least 2 symbols to compare"},
            "text": "Please provide at least two stocks to compare, for example: Compare AAPL and MSFT."
        }

    if intent == "price":
        json_result = get_stock_price(symbols[0])
        text_result = format_price(json_result)

        return {
            "json": json_result,
            "text": text_result
        }

    elif intent == "fundamentals":
        json_result = get_stock_fundamentals(symbols[0])
        text_result = format_fundamentals(json_result)

        return {
            "json": json_result,
            "text": text_result
        }

    elif intent == "compare":
        json_result = compare_stocks(symbols)
        text_result = format_compare(json_result)

        return {
            "json": json_result,
            "text": text_result
        }

    else:
        return {
            "json": {},
            "text": "Sorry, I couldn't understand the request."
        }