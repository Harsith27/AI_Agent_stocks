def format_price(result):

    if "error" in result:
        return f"Error for {result.get('symbol')}: {result['error']}"

    return (
        f"{result.get('symbol')} is trading at ${result.get('current_price')}. "
        f"It changed by {result.get('change')} "
        f"({result.get('change_percent')}%) from previous close."
    )


def format_fundamentals(result):

    if "error" in result:
        return f"Error for {result.get('symbol')}: {result['error']}"

    return (
        f"{result.get('symbol')} fundamentals:\n"
        f"Market Cap: {result.get('market_cap')}\n"
        f"P/E Ratio: {result.get('pe_ratio')}\n"
        f"EPS: {result.get('eps')}"
    )


def format_compare(results):
    if not results:
        return "No stocks to compare."

    lines = ["Stock comparison summary:"]
    valid = []

    for i, r in enumerate(results, start=1):
        symbol = r.get("symbol", "Unknown")

        if "error" in r:
            lines.append(f"{i}. {symbol}: Error - {r['error']}")
            continue

        valid.append(r)

        current = r.get("current_price")
        change = r.get("change")
        change_percent = r.get("change_percent")

        change_sign = "+" if isinstance(change, (int, float)) and change > 0 else ""
        percent_sign = "+" if isinstance(change_percent, (int, float)) and change_percent > 0 else ""

        lines.append(
            f"{i}. {symbol}: ${current} ({percent_sign}{change_percent}% | {change_sign}{change} vs prev close)"
        )

    if valid:
        top = valid[0]
        lines.append("")
        lines.append(
            f"Top performer: {top.get('symbol')} ({top.get('change_percent')}%)."
        )

    return "\n".join(lines)