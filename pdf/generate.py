"""
PDF Generator — Stock Research Report

Orchestrates:
  1. Stock chart PNG               (scraper/stock_chart.py — via yfinance + mplfinance)
  2. Yahoo Finance data            (scraper/yahoo_finance_extended.py — via yfinance)
  3. HTML template render          (pdf/template.py)
  4. WeasyPrint HTML -> PDF        (no browser / Chromium needed)

CLI usage:
  python -m pdf.generate --symbol=ASIANPAINT --exchange=NSE --yahoo=ASIANPAINT.BO \
    --trade="BUY ASIANPAINT 3000 CE 30/JUN/2026" \
    --entry="Rs. 15 - 17" --sl="Rs. 5" --targets="Rs. 28 / 40" \
    --horizon=BTST --output=./report.pdf
"""

import argparse
import base64
import os
import time
from datetime import datetime

from weasyprint import HTML

from scraper.stock_chart import scrape_stock_chart
from scraper.yahoo_finance_extended import scrape_yahoo_finance_extended
from pdf.template import build_report_html


MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def today_string() -> str:
    d = datetime.now()
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def log_stage_start(stage: str, details: str | None = None) -> float:
    msg = f"[pdf-gen] >>> {stage}"
    if details:
        msg += f" | {details}"
    print(msg)
    return time.time()


def log_stage_end(stage: str, started_at: float, details: str | None = None):
    elapsed = (time.time() - started_at) * 1000
    msg = f"[pdf-gen] <<< {stage} completed in {elapsed:.0f}ms"
    if details:
        msg += f" | {details}"
    print(msg)


def generate_stock_report_pdf(opts: dict) -> dict:
    symbol = opts["symbol"].upper().strip()
    exchange = opts.get("exchange") or "NSE"
    yahoo_suffix = "BO" if exchange == "BSE" else "NS"
    yahoo_symbol = opts.get("yahooSymbol") or f"{symbol}.{yahoo_suffix}"

    pdf_path = opts.get("outputPath")
    existing_chart_path = opts.get("existingChartPath")
    manual_price = opts.get("manualPrice")

    print(f"[pdf-gen] request received", {
        "symbol": symbol,
        "exchange": exchange,
        "yahooSymbol": yahoo_symbol,
        "outputPath": pdf_path,
        "hasExistingChart": bool(existing_chart_path),
        "hasManualPrice": bool(manual_price),
    })

    chart_file_owned = False

    # Step 1: Chart screenshot
    if existing_chart_path:
        t0 = log_stage_start("chart", f"using existing chart {existing_chart_path}")
        chart_path = existing_chart_path
        with open(chart_path, "rb") as f:
            chart_base64 = base64.b64encode(f.read()).decode("ascii")
        log_stage_end("chart", t0, f"read {len(chart_base64)} base64 chars")
    else:
        t0 = log_stage_start("chart scrape", f"{exchange}:{symbol}")
        chart_result = scrape_stock_chart(symbol, exchange)
        chart_path = chart_result["file_path"]
        chart_base64 = base64.b64encode(chart_result["buffer"]).decode("ascii")
        chart_file_owned = bool(chart_path)
        log_stage_end("chart scrape", t0, f"fetched {len(chart_result['buffer'])} bytes")

    # Step 2: Yahoo Finance extended scrape
    current_market_price = None
    company_description = opts.get("companyDescription")
    sector = opts.get("sector")
    company_website = opts.get("companyWebsite")
    financial_metrics = opts.get("financialMetrics")
    technical_snapshot = opts.get("technicalSnapshot")

    if manual_price:
        t0 = log_stage_start("yahoo", "using manual price")
        current_market_price = manual_price
        log_stage_end("yahoo", t0, f"manual price={current_market_price}")
    else:
        t0 = log_stage_start("yahoo extended fetch", yahoo_symbol)
        ext = scrape_yahoo_finance_extended(yahoo_symbol)
        current_market_price = f"Rs. {ext['currentPrice']}" if ext["currentPrice"] else "N/A"
        company_description = company_description or ext.get("companyDescription")
        sector = sector or ext.get("sector")
        company_website = company_website or ext.get("companyWebsite")
        financial_metrics = financial_metrics or ext.get("financialMetrics")
        technical_snapshot = technical_snapshot or ext.get("technicalSnapshot")
        log_stage_end("yahoo extended fetch", t0, f"currentMarketPrice={current_market_price}")

    # Step 3: Build HTML
    public_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public")

    signature_path = os.path.join(public_dir, "signature.png")
    signature_base64 = None
    if os.path.exists(signature_path):
        with open(signature_path, "rb") as f:
            signature_base64 = base64.b64encode(f.read()).decode("ascii")

    logo_path = os.path.join(public_dir, "WealthFino_Logo.png")
    logo_base64 = None
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            logo_base64 = base64.b64encode(f.read()).decode("ascii")

    report_data = {
        "advisorName": opts.get("advisorName") or "Krishna Kumar Pathak",
        "sebiRegistration": opts.get("sebiRegistration") or "INH300009914",
        "securityName": opts.get("securityName") or f"{symbol} Ltd.",
        "reportDate": opts.get("reportDate") or today_string(),
        "currentMarketPrice": current_market_price or "N/A",
        "chartBase64": chart_base64,
        "tradeHeadline": opts.get("tradeHeadline") or f"BUY {symbol}",
        "entryPriceRange": opts.get("entryPriceRange") or "—",
        "stopLoss": opts.get("stopLoss") or "—",
        "targets": opts.get("targets") or "—",
        "timeHorizon": opts.get("timeHorizon") or "—",
        "phone": opts.get("phone") or "9883455700",
        "email": opts.get("email") or "skrishna.sk4@gmail.com",
        "website2": opts.get("website") or "krishnapathak.com/",
        "signatureBase64": signature_base64,
        "logoBase64": logo_base64,
        "companyDescription": company_description,
        "sector": sector,
        "website": company_website,
        "financialMetrics": financial_metrics,
        "technicalSnapshot": technical_snapshot,
        "rationale": opts.get("rationale"),
    }

    t_html = log_stage_start("html build")
    html = build_report_html(report_data)
    log_stage_end("html build", t_html, f"htmlLength={len(html)} chars (~{len(html) // 1024}KB)")

    # Step 4: WeasyPrint -> PDF
    print("[pdf-gen] === STEP 4: PDF render START ===")
    t_render = log_stage_start("pdf render", pdf_path)

    pdf_buffer = HTML(string=html).write_pdf()
    print(f"[pdf-gen] weasyprint generated PDF ({len(pdf_buffer)} bytes)")

    if pdf_path:
        os.makedirs(os.path.dirname(pdf_path) or ".", exist_ok=True)
        with open(pdf_path, "wb") as f:
            f.write(pdf_buffer)
        print(f"[pdf-gen] saved -> {pdf_path}")

    log_stage_end("pdf render", t_render, f"bytes={len(pdf_buffer)}")
    print("[pdf-gen] === STEP 4: PDF render DONE ===")

    # Cleanup chart file
    if chart_file_owned and chart_path:
        try:
            os.unlink(chart_path)
            print(f"[pdf-gen] cleanup: removed chart file {chart_path}")
        except Exception as e:
            print(f"[pdf-gen] failed to remove chart {chart_path}: {e}")

    return {
        "pdfPath": pdf_path,
        "pdfBuffer": pdf_buffer,
        "chartPath": chart_path,
        "currentMarketPrice": current_market_price or "N/A",
    }


def main():
    parser = argparse.ArgumentParser(description="Generate stock report PDF")
    parser.add_argument("--symbol", default="ASIANPAINT")
    parser.add_argument("--exchange", default="NSE")
    parser.add_argument("--yahoo", dest="yahooSymbol")
    parser.add_argument("--security", dest="securityName")
    parser.add_argument("--advisor", dest="advisorName")
    parser.add_argument("--sebi", dest="sebiRegistration")
    parser.add_argument("--date", dest="reportDate")
    parser.add_argument("--trade", dest="tradeHeadline")
    parser.add_argument("--entry", dest="entryPriceRange")
    parser.add_argument("--sl", dest="stopLoss")
    parser.add_argument("--targets")
    parser.add_argument("--horizon", dest="timeHorizon")
    parser.add_argument("--phone")
    parser.add_argument("--email")
    parser.add_argument("--website")
    parser.add_argument("--output", dest="outputPath")
    parser.add_argument("--chart", dest="existingChartPath")
    parser.add_argument("--price", dest="manualPrice")
    args = parser.parse_args()

    opts = {k: v for k, v in vars(args).items() if v is not None}

    print(f"\n📄  Stock Report PDF Generator\n")
    print(f"  Symbol   : {opts.get('symbol')}")
    print(f"  Exchange : {opts.get('exchange')}")
    cli_exchange = opts.get("exchange") or "NSE"
    cli_suffix = "BO" if cli_exchange == "BSE" else "NS"
    yahoo_default = f"{opts['symbol'].upper()}.{cli_suffix}"
    print(f"  Yahoo    : {opts.get('yahooSymbol') or yahoo_default}")
    print()

    result = generate_stock_report_pdf(opts)
    print(f"\n🎉  Done!\n")
    print(f"  PDF   -> {result['pdfPath']}")
    print(f"  Chart -> {result['chartPath']}")
    print(f"  Price : {result['currentMarketPrice']}\n")


if __name__ == "__main__":
    main()
