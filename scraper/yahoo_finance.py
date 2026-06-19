"""
Yahoo Finance Stock Data Scraper

Extracts: current price, market cap, PE ratio, 52-week range
from Yahoo Finance via yfinance.

Symbol formats:
  BSE Indian stocks : ASIANPAINT.BO
  NSE Indian stocks : INFY.NS
  US stocks         : AAPL, MSFT

CLI usage:
  python -m scraper.yahoo_finance ASIANPAINT.BO
  python -m scraper.yahoo_finance INFY.NS
"""

from scraper.yahoo_finance_extended import scrape_yahoo_finance_extended


def scrape_yahoo_finance(symbol: str) -> dict:
    upper_symbol = symbol.upper().strip()
    source_url = f"https://finance.yahoo.com/quote/{upper_symbol}/"

    print(f"[yahoo-scraper] fetching {source_url}")

    ext = scrape_yahoo_finance_extended(upper_symbol)

    result = {
        "symbol": upper_symbol,
        "currentPrice": ext["currentPrice"],
        "marketCap": ext["marketCap"],
        "peRatio": ext["peRatio"],
        "weekRange52": ext["weekRange52"],
        "fetchedAt": ext["fetchedAt"],
        "sourceUrl": source_url,
    }

    print(f"[yahoo-scraper] result: {result}")
    return result


def main():
    import sys
    if len(sys.argv) < 2 or not sys.argv[1] or sys.argv[1].startswith("--"):
        print("""
  ❌  No symbol provided.

  Usage:
    python -m scraper.yahoo_finance <SYMBOL>

  Examples:
    python -m scraper.yahoo_finance ASIANPAINT.BO
    python -m scraper.yahoo_finance INFY.NS
    python -m scraper.yahoo_finance AAPL
        """)
        sys.exit(1)

    symbol = sys.argv[1]
    print("\n📊  Yahoo Finance Scraper\n")
    data = scrape_yahoo_finance(symbol)
    print(f"\n✅  Data fetched:\n")
    print(f"  Symbol        : {data['symbol']}")
    print(f"  Current Price : {data['currentPrice'] or 'N/A'}")
    print(f"  Market Cap    : {data['marketCap'] or 'N/A'}")
    print(f"  PE Ratio      : {data['peRatio'] or 'N/A'}")
    print(f"  52 Week Range : {data['weekRange52'] or 'N/A'}")
    print(f"  Fetched At    : {data['fetchedAt']}")
    print(f"  Source        : {data['sourceUrl']}\n")


if __name__ == "__main__":
    main()
