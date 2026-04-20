import yfinance as yf
import json
from urllib.parse import quote
from urllib.request import Request, urlopen


def _symbol_candidates(raw: str):
    text = raw.strip().upper()
    compact = "".join(ch for ch in text if ch.isalnum() or ch in ".")
    candidates = []

    def add(value: str):
        if value and value not in candidates:
            candidates.append(value)

    add(text)
    add(compact)

    # Handle user formats like "RELIANCE NS" or "RELIANCE BSE".
    parts = text.replace("-", " ").split()
    if len(parts) >= 2:
        base = "".join(ch for ch in parts[0] if ch.isalnum())
        exch = parts[1]
        if exch in ("NS", "NSE"):
            add(f"{base}.NS")
        if exch in ("BO", "BS", "BSE"):
            add(f"{base}.BO")

    # If user gave plain symbol without exchange, try common Yahoo India suffixes.
    if "." not in compact and compact.isalnum():
        add(f"{compact}.NS")
        add(f"{compact}.BO")

    return candidates


def _has_history_data(symbol: str) -> bool:
    try:
        hist = yf.Ticker(symbol).history(period="5d")
        return hist is not None and not hist.empty
    except Exception:
        return False


def _search_symbol_yahoo(query: str):
    url = f"https://query1.finance.yahoo.com/v1/finance/search?q={quote(query)}"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urlopen(req, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None

    quotes = payload.get("quotes", [])
    for q in quotes:
        symbol = q.get("symbol")
        quote_type = (q.get("quoteType") or "").upper()
        if not symbol:
            continue
        if quote_type not in ("EQUITY", "ETF"):
            continue
        if _has_history_data(symbol):
            return symbol.upper()

    return None


def resolve_symbol(symbol_or_name: str):
    if not symbol_or_name:
        return None

    raw = str(symbol_or_name).strip()
    if not raw:
        return None

    # Fast path(s): validate direct and exchange-suffixed symbol candidates.
    for candidate in _symbol_candidates(raw):
        if _has_history_data(candidate):
            return candidate

    # Fallback: resolve company name / bad symbol using Yahoo search.
    return _search_symbol_yahoo(raw)

def get_ticker(symbol):
    resolved = resolve_symbol(symbol) or str(symbol).upper()
    return yf.Ticker(resolved)


def get_price(symbol):
    resolved = resolve_symbol(symbol)
    if not resolved:
        return {
            "error": f"Could not find a listed Yahoo Finance symbol for '{symbol}'. Try exchange format like TCS.NS or TCS.BO.",
            "symbol": symbol
        }

    stock = yf.Ticker(resolved)
    hist = stock.history(period="2d")

    if hist is None or hist.empty:
        return {
            "error": f"No recent market data found for '{resolved}'.",
            "symbol": resolved
        }

    current_price = float(hist["Close"].iloc[-1])
    previous_close = float(hist["Close"].iloc[-2]) if len(hist) > 1 else current_price
    change = current_price - previous_close
    change_percent = (change / previous_close * 100) if previous_close != 0 else 0

    return {
        "symbol": resolved,
        "input_symbol": symbol,
        "current_price": round(current_price, 2),
        "previous_close": round(previous_close, 2),
        "change": round(change, 2),
        "change_percent": round(change_percent, 2)
    }


def get_fundamentals(symbol):
    resolved = resolve_symbol(symbol)
    if not resolved:
        return {
            "error": f"Could not find a listed Yahoo Finance symbol for '{symbol}'. Try exchange format like TCS.NS or TCS.BO.",
            "symbol": symbol
        }

    stock = yf.Ticker(resolved)
    info = stock.info

    market_cap = info.get("marketCap")
    pe_ratio = info.get("trailingPE")
    eps = info.get("epsTrailingTwelveMonths")

    if market_cap is None and pe_ratio is None and eps is None:
        return {
            "error": f"No fundamentals data available for '{resolved}'.",
            "symbol": resolved
        }

    return {
        "symbol": resolved,
        "input_symbol": symbol,
        "market_cap": market_cap,
        "pe_ratio": pe_ratio,
        "eps": eps
    }


def get_history(symbol, period="5d"):
    resolved = resolve_symbol(symbol) or str(symbol).upper()
    stock = yf.Ticker(resolved)
    hist = stock.history(period=period)
    return hist

if __name__ == "__main__":
    print("Testing Yahoo Client...\n")

    symbol = "AAPL"

    print("PRICE:")
    print(get_price(symbol))

    print("\nFUNDAMENTALS:")
    print(get_fundamentals(symbol))

    print("\nHISTORY (last 5 days):")
    print(get_history(symbol))