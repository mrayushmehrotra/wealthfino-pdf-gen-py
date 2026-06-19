"""
Stock Chart Generator — no browser, no external API

Fetches OHLC data via yfinance and renders a candlestick chart PNG
locally using mplfinance (matplotlib). No Chromium, no QuickChart.io.

CLI usage:
  python -m scraper.stock_chart INFY [--exchange=NSE] [--output=./out.png]
"""

import argparse
import io
import os
import time
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplfinance as mpf
import requests
import yfinance as yf


def _make_yf_session() -> requests.Session:
    """Return a requests session with a browser User-Agent.

    Cloud IPs (Render, AWS, etc.) are often rate-limited by Yahoo Finance
    when using the default yfinance User-Agent.  Spoofing a real browser
    User-Agent reliably bypasses this on most deployments.
    """
    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })
    return session


def to_yahoo_symbol(symbol: str, exchange: str) -> str:
    s = symbol.upper().strip()
    if "." in s:
        return s
    suffix = "BO" if exchange.upper() == "BSE" else "NS"
    return f"{s}.{suffix}"


def scrape_stock_chart(symbol: str, exchange: str = "NSE", output_path: str | None = None) -> dict:
    upper_symbol = symbol.upper().strip()
    yahoo_sym = to_yahoo_symbol(upper_symbol, exchange)

    print(f"[chart] fetching OHLC data for {yahoo_sym}")

    session = _make_yf_session()
    ticker = yf.Ticker(yahoo_sym, session=session)
    end = datetime.now()
    start = end - timedelta(days=180)

    # Retry up to 3 times — cloud IPs can hit transient Yahoo rate limits
    df = None
    last_error = None
    for attempt in range(1, 4):
        try:
            df = ticker.history(
                start=start.strftime("%Y-%m-%d"),
                end=end.strftime("%Y-%m-%d"),
                interval="1d",
            )
            if not df.empty:
                break
            print(f"[chart] attempt {attempt}: empty response, retrying...")
        except Exception as e:
            last_error = e
            print(f"[chart] attempt {attempt} error: {e}")
        if attempt < 3:
            time.sleep(2 * attempt)   # 2s, 4s back-off

    if df is None or df.empty:
        msg = (
            f"Could not fetch chart data for '{yahoo_sym}'. "
            "The symbol may be invalid, delisted, or Yahoo Finance is temporarily "
            "unavailable. Try using the manual price field and retry."
        )
        if last_error:
            msg += f" (last error: {last_error})"
        raise ValueError(msg)

    print(f"[chart] got {len(df)} OHLC bars for {yahoo_sym}")
    df_tail = df.tail(90)

    mc = mpf.make_marketcolors(
        up="#4bc064", down="#ff5252", edge={"up":"#4bc064","down":"#ff5252"},
        wick={"up":"#4bc064","down":"#ff5252"},
    )
    style = mpf.make_mpf_style(
        base_mpf_style="nightclouds",
        marketcolors=mc,
        y_on_right=False,
    )

    fig, axes = mpf.plot(
        df_tail,
        type="candle",
        style=style,
        volume=False,
        title=f"{exchange}:{upper_symbol} — Last 90 Days",
        ylabel="Price",
        figsize=(12, 6),
        returnfig=True,
    )

    fig.patch.set_facecolor("#1a1a2e")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor="#1a1a2e")
    plt.close(fig)
    buf.seek(0)
    buffer = buf.read()

    print(f"[chart] generated PNG buffer ({len(buffer)} bytes)")

    file_path = None
    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(buffer)
        print(f"[chart] saved -> {output_path}")
        file_path = output_path

    return {"file_path": file_path, "buffer": buffer, "symbol": upper_symbol, "exchange": exchange}


def main():
    parser = argparse.ArgumentParser(description="Generate stock chart PNG via mplfinance + yfinance")
    parser.add_argument("symbol", help="Stock symbol (e.g. INFY)")
    parser.add_argument("--exchange", default="NSE", help="Exchange (NSE or BSE)")
    parser.add_argument("--output", help="Output PNG file path")
    args = parser.parse_args()

    print("\n📈  Stock Chart Generator (yfinance + mplfinance)\n")
    result = scrape_stock_chart(args.symbol, args.exchange, args.output)
    print(f"\n🎉  Chart generated!")
    if result["file_path"]:
        print(f"    Saved -> {result['file_path']}")
    print(f"    Buffer size: {len(result['buffer'])} bytes\n")


if __name__ == "__main__":
    main()
