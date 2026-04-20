from services.yahoo_client import get_fundamentals


def get_stock_fundamentals(symbol):
    data = get_fundamentals(symbol)

    if not data:
        return {
            "error": "No data available",
            "symbol": symbol
        }

    if "error" in data:
        return data

    return {
        "symbol": data.get("symbol", symbol),
        "input_symbol": data.get("input_symbol", symbol),
        "market_cap": data.get("market_cap"),
        "pe_ratio": data.get("pe_ratio"),
        "eps": data.get("eps")
    }

if __name__ == "__main__":
    print(get_stock_fundamentals("AAPL"))