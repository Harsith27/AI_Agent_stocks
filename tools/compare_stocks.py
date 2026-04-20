from tools.stock_price import get_stock_price


def compare_stocks(symbols):
    results = []

    for symbol in symbols:
        data = get_stock_price(symbol)

        if "error" in data:
            results.append({
                "symbol": symbol,
                "error": data["error"]
            })
            continue

        current = data.get("current_price")
        prev = data.get("previous_close")

        if current is None or prev is None:
            results.append({
                "symbol": symbol,
                "error": "No data"
            })
            continue

        change = current - prev
        change_percent = (change / prev) * 100 if prev else 0

        results.append({
            "symbol": symbol,
            "current_price": current,
            "previous_close": prev,
            "change": round(change, 2),
            "change_percent": round(change_percent, 2)
        })

    # sort by best performer
    results = sorted(
        results,
        key=lambda x: x.get("change_percent", -999),
        reverse=True
    )

    return results

if __name__ == "__main__":
    print(compare_stocks(["AAPL", "MSFT", "GOOGL"]))