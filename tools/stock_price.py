from services.yahoo_client import get_price


def get_stock_price(symbol: str):
    return get_price(symbol)


# quick test
if __name__ == "__main__":
    print(get_stock_price("AAPL"))