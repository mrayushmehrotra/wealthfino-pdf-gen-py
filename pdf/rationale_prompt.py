"""
Builds a copy-paste AI prompt for generating Investment Rationale text.
"""


def fmt_metrics(items: list[dict]) -> str:
    lines = []
    for m in items:
        if m.get("value") and m["value"] != "—":
            lines.append(f"  - {m['label']}: {m['value']}")
    return "\n".join(lines)


def build_rationale_ai_prompt(input_data: dict) -> str:
    symbol = input_data.get("symbol", "")
    exchange = input_data.get("exchange", "NSE")
    security_name = input_data.get("securityName")
    trade_headline = input_data.get("tradeHeadline", "")
    entry_price_range = input_data.get("entryPriceRange", "")
    stop_loss = input_data.get("stopLoss", "")
    targets = input_data.get("targets", "")
    time_horizon = input_data.get("timeHorizon", "")
    manual_price = input_data.get("manualPrice")
    scraped = input_data.get("scraped", {})

    company = security_name or f"{symbol} Ltd. ({symbol})"
    current_price = manual_price or (
        f"INR {scraped.get('currentPrice')}" if scraped.get("currentPrice") else "N/A"
    )
    metrics_block = fmt_metrics(scraped.get("financialMetrics") or [])
    technical_block = fmt_metrics(scraped.get("technicalSnapshot") or [])

    return f"""You are a SEBI-registered equity research analyst. Write the "Investment Rationale" section for a professional stock research report.

Write 4-5 well-structured paragraphs in formal, confident analyst tone — similar to institutional research notes. Use the trade details and scraped market data below. Weave in specific numbers (market cap, P/E, margins, 52-week range, moving averages, etc.) naturally. Do NOT use bullet points or markdown headings. Output plain paragraphs only, separated by a single blank line between each paragraph.

The opening paragraph must:
- State the recommended action (BUY/SELL) from the trade headline
- Mention the instrument (e.g. {trade_headline})
- Include entry price range, targets, and time horizon ({time_horizon})

Subsequent paragraphs should cover, where data is available:
1. Company overview — sector, market position, business description
2. Financial fundamentals — P/E, profitability, revenue/growth, margins from the metrics
3. Balance sheet / financial health — debt, liquidity, cash flow if inferable from metrics
4. Technical / market sentiment — current price vs 52-week high/low, moving averages, upside potential
5. Closing paragraph — compelling summary tying the trade recommendation to the fundamentals

---
TRADE RECOMMENDATION
  - Headline: {trade_headline}
  - Entry Price Range: {entry_price_range}
  - Target(s): {targets}
  - Stop Loss: {stop_loss}
  - Time Horizon: {time_horizon}

SECURITY
  - Symbol: {symbol}
  - Exchange: {exchange}
  - Company: {company}
  - Yahoo Symbol: {scraped.get('symbol', 'N/A')}

MARKET DATA (Yahoo Finance — scraped {scraped.get('fetchedAt', 'N/A')})
  - Current Market Price: {current_price}
  - Market Cap: {scraped.get('marketCap', 'N/A')}
  - P/E Ratio (TTM): {scraped.get('peRatio', 'N/A')}
  - 52-Week Range: {scraped.get('weekRange52', 'N/A')}
  - Sector: {scraped.get('sector', 'N/A')}
  - Industry: {scraped.get('industry', 'N/A')}
  - Company Website: {scraped.get('companyWebsite', 'N/A')}

COMPANY DESCRIPTION
{scraped.get('companyDescription') or 'Not available — infer from sector and company name.'}

KEY FINANCIAL METRICS
{metrics_block or '  - (not available)'}

TECHNICAL SNAPSHOT
{technical_block or '  - (not available)'}

---
EXAMPLE STYLE (match this tone and depth, but use the actual data above):

"We recommend a BUY action on the ASIANPAINT 3000 CE with an entry price range of INR 15-17 and targets set at INR 28 and INR 40. This recommendation is grounded in Asian Paints Ltd.'s robust operational strengths, substantial market presence, and a favorable growth trajectory supported by solid financial metrics, making it an attractive investment opportunity in the near term."

Now write the full Investment Rationale (4-5 paragraphs) using ONLY the data provided above."""
