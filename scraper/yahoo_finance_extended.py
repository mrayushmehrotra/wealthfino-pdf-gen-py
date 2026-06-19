"""
Yahoo Finance Extended Scraper — Playwright-free

Uses the `yfinance` package which calls Yahoo Finance's
unofficial API directly (no browser / Chromium required).

Data collected:
  - quote          -> currentPrice, marketCap, peRatio, 52W range
  - summary        -> companyDescription (longBusinessSummary), sector, website
  - summary        -> financial metrics + technical snapshot
"""

from datetime import datetime

import requests
import yfinance as yf


def _make_yf_session() -> requests.Session:
    """Return a requests session with a browser User-Agent.

    Cloud IPs (Render, AWS, etc.) are often blocked by Yahoo Finance
    when using the default yfinance User-Agent.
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


def fmt(value: float | None, decimals: int = 2) -> str | None:
    if value is None:
        return None
    return f"{value:.{decimals}f}"


def fmt_currency(value: float | None) -> str | None:
    if value is None:
        return None
    v = abs(value)
    if v >= 1e12:
        return f"{v / 1e12:.2f}T"
    if v >= 1e9:
        return f"{v / 1e9:.2f}B"
    if v >= 1e6:
        return f"{v / 1e6:.2f}M"
    return f"{value:.2f}"


def fmt_percent(value: float | None) -> str | None:
    if value is None:
        return None
    return f"{value * 100:.2f}%"


def log_step(step: str, message: str, extra: dict | None = None):
    ts = datetime.now().isoformat()
    if extra:
        print(f"[yahoo-ext] [{ts}] {step}: {message} {extra}")
    else:
        print(f"[yahoo-ext] [{ts}] {step}: {message}")


def scrape_yahoo_finance_extended(symbol: str) -> dict:
    upper = symbol.upper().strip()
    log_step("main", "fetching data via yfinance", {"symbol": upper})
    t_total = datetime.now()

    session = _make_yf_session()
    ticker = yf.Ticker(upper, session=session)

    try:
        info = ticker.info
    except Exception as e:
        log_step("info", "FAILED", {"error": str(e)})
        info = {}

    current_price = fmt(info.get("currentPrice") or info.get("regularMarketPrice"))
    market_cap = fmt_currency(info.get("marketCap"))
    pe_ratio = fmt(info.get("trailingPE"))
    week_range_52 = None
    if info.get("fiftyTwoWeekLow") is not None and info.get("fiftyTwoWeekHigh") is not None:
        week_range_52 = f"{fmt(info['fiftyTwoWeekLow'])} - {fmt(info['fiftyTwoWeekHigh'])}"

    log_step("quote", "extracted", {
        "currentPrice": current_price,
        "marketCap": market_cap,
        "peRatio": pe_ratio,
        "weekRange52": week_range_52,
    })

    company_description = info.get("longBusinessSummary")
    sector = info.get("sector")
    industry = info.get("industry")
    company_website = info.get("website")

    log_step("profile", "extracted", {
        "sector": sector,
        "industry": industry,
        "hasDescription": bool(company_description),
        "descriptionLength": len(company_description) if company_description else 0,
    })

    pb_ratio = fmt(info.get("priceToBook"))
    roe = fmt_percent(info.get("returnOnEquity"))
    profit_margin = fmt_percent(info.get("profitMargins"))
    debt_equity = fmt(info.get("debtToEquity"))

    financial_metrics = [
        {"label": "Market Cap (₹ Cr)", "value": market_cap or "—"},
        {"label": "P/E Ratio (TTM)", "value": pe_ratio or "—"},
        {"label": "P/B Ratio (MRQ)", "value": pb_ratio or "—"},
        {"label": "Return on Equity (TTM)", "value": roe or "—"},
        {"label": "Profit Margin", "value": profit_margin or "—"},
        {"label": "Debt to Equity (MRQ)", "value": debt_equity or "—"},
    ]

    week52_high = fmt(info.get("fiftyTwoWeekHigh"))
    week52_low = fmt(info.get("fiftyTwoWeekLow"))
    ma50 = fmt(info.get("fiftyDayAverage"))
    ma200 = fmt(info.get("twoHundredDayAverage"))

    technical_snapshot = [
        {"label": "52-Week High", "value": f"Rs. {week52_high}" if week52_high else "—"},
        {"label": "52-Week Low", "value": f"Rs. {week52_low}" if week52_low else "—"},
        {"label": "50-Day Moving Avg.", "value": f"Rs. {ma50}" if ma50 else "—"},
        {"label": "200-Day Moving Avg.", "value": f"Rs. {ma200}" if ma200 else "—"},
    ]

    log_step("stats", "SCRAPED STATS SUMMARY", {
        "marketCap": market_cap,
        "peRatioTTM": pe_ratio,
        "pbRatio": pb_ratio,
        "roe": roe,
        "profitMargin": profit_margin,
        "debtEquity": debt_equity,
        "week52High": week52_high,
        "week52Low": week52_low,
        "ma50": ma50,
        "ma200": ma200,
    })

    result = {
        "symbol": upper,
        "currentPrice": current_price,
        "marketCap": market_cap,
        "peRatio": pe_ratio,
        "weekRange52": week_range_52,
        "companyDescription": company_description,
        "sector": sector,
        "industry": industry,
        "companyWebsite": company_website,
        "financialMetrics": financial_metrics,
        "technicalSnapshot": technical_snapshot,
        "fetchedAt": datetime.now().isoformat(),
    }

    elapsed = (datetime.now() - t_total).total_seconds() * 1000
    log_step("main", f"=== ALL DONE ({elapsed:.0f}ms) ===", {
        "symbol": result["symbol"],
        "currentPrice": result["currentPrice"],
        "marketCap": result["marketCap"],
        "peRatio": result["peRatio"],
        "weekRange52": result["weekRange52"],
        "sector": result["sector"],
        "industry": result["industry"],
        "companyWebsite": result["companyWebsite"],
        "hasDescription": bool(result["companyDescription"]),
        "descriptionSnippet": (result["companyDescription"] or "")[:120] if result["companyDescription"] else None,
        "financialMetrics": result["financialMetrics"],
        "technicalSnapshot": result["technicalSnapshot"],
        "fetchedAt": result["fetchedAt"],
    })

    return result


if __name__ == "__main__":
    import sys
    symbol = sys.argv[1] if len(sys.argv) > 1 else "ASIANPAINT.BO"
    result = scrape_yahoo_finance_extended(symbol)
    import json
    print(json.dumps(result, indent=2))
