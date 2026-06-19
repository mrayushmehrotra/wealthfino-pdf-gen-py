"""
Stock Scraper — FastAPI REST API

Start:
  uvicorn api.server:app --reload

── Chart (TradingView) endpoints ──────────────────────────────────────────
  GET /chart/:symbol             → PNG image (inline)
  GET /chart/:symbol/base64      → { symbol, exchange, base64, mimeType }
  GET /chart/:symbol/info        → { symbol, exchange, filePath, sizeBytes }
  Query: ?exchange=NSE (default)

── Quote (Yahoo Finance) endpoints ────────────────────────────────────────
  GET /quote/:symbol             → { currentPrice, marketCap, peRatio, weekRange52 }
  Query: ?exchange=BO  → auto-appends suffix (ASIANPAINT → ASIANPAINT.BO)
          pass the full symbol to skip auto-suffix: ASIANPAINT.BO
"""

import asyncio
import os
import re
import base64
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import Response, HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from scraper.stock_chart import scrape_stock_chart
from scraper.yahoo_finance import scrape_yahoo_finance
from pdf.generate import generate_stock_report_pdf

PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"

app = FastAPI(title="WealthFino PDF Generator", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Concurrency guard
active_scrapes = 0
MAX_CONCURRENT = 2

CHART_SYMBOL_RE = re.compile(r"^[A-Z0-9&.\-]{1,20}$")
YAHOO_SYMBOL_RE = re.compile(r"^[A-Z0-9^&.\-]{1,30}$")


async def with_scrape_limit(sync_fn, *args, **kwargs):
    global active_scrapes
    if active_scrapes >= MAX_CONCURRENT:
        raise HTTPException(
            status_code=429,
            detail=f"Too many concurrent scrape requests (max {MAX_CONCURRENT}). Please retry shortly."
        )
    active_scrapes += 1
    try:
        return await asyncio.to_thread(sync_fn, *args, **kwargs)
    finally:
        active_scrapes -= 1


@app.get("/")
@app.get("/ui")
async def serve_ui():
    html_path = PUBLIC_DIR / "index.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="UI not found")
    html = html_path.read_text(encoding="utf-8")
    return HTMLResponse(html)


@app.get("/api")
async def api_info():
    return {
        "service": "Stock Scraper API",
        "version": "2.0.0",
        "status": "ok",
        "activeScrapes": active_scrapes,
        "maxConcurrent": MAX_CONCURRENT,
        "endpoints": {
            "GET /": "PDF Generator frontend UI",
            "GET /chart/:symbol": "PNG chart image from TradingView",
            "GET /chart/:symbol/base64": "{ symbol, exchange, base64, mimeType }",
            "GET /chart/:symbol/info": "{ symbol, exchange, filePath, sizeBytes, savedAt }",
            "GET /quote/:symbol": "{ currentPrice, marketCap, peRatio, weekRange52, fetchedAt }",
            "POST /pdf": "Full stock report PDF (chart + quote + trade details)",
        },
    }


@app.get("/chart/{symbol}")
async def chart_png(symbol: str, exchange: str = Query("NSE")):
    symbol = symbol.upper()
    if not CHART_SYMBOL_RE.match(symbol):
        raise HTTPException(status_code=400, detail="Invalid symbol format")

    try:
        result = await with_scrape_limit(scrape_stock_chart, symbol, exchange)
        return Response(
            content=result["buffer"],
            media_type="image/png",
            headers={
                "Content-Disposition": f'inline; filename="{symbol}_chart.png"',
                "Cache-Control": "no-store",
                "X-Symbol": symbol,
                "X-Exchange": exchange,
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chart/{symbol}/base64")
async def chart_base64(symbol: str, exchange: str = Query("NSE")):
    symbol = symbol.upper()
    if not CHART_SYMBOL_RE.match(symbol):
        raise HTTPException(status_code=400, detail="Invalid symbol format")

    try:
        result = await with_scrape_limit(scrape_stock_chart, symbol, exchange)
        return {
            "symbol": symbol,
            "exchange": exchange,
            "mimeType": "image/png",
            "base64": base64.b64encode(result["buffer"]).decode("ascii"),
            "savedAt": datetime.now().isoformat(),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chart/{symbol}/info")
async def chart_info(symbol: str, exchange: str = Query("NSE")):
    symbol = symbol.upper()
    if not CHART_SYMBOL_RE.match(symbol):
        raise HTTPException(status_code=400, detail="Invalid symbol format")

    try:
        result = await with_scrape_limit(scrape_stock_chart, symbol, exchange)
        return {
            "symbol": symbol,
            "exchange": exchange,
            "sizeBytes": len(result["buffer"]),
            "note": "Chart generated in-memory via QuickChart.io",
            "savedAt": datetime.now().isoformat(),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/quote/{symbol}")
async def get_quote(symbol: str, exchange: str = Query(None)):
    symbol = symbol.upper()

    if exchange and "." not in symbol:
        symbol = f"{symbol}.{exchange.upper()}"

    if not YAHOO_SYMBOL_RE.match(symbol):
        raise HTTPException(status_code=400, detail="Invalid symbol format")

    try:
        data = await with_scrape_limit(scrape_yahoo_finance, symbol)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/pdf")
async def generate_pdf(body: dict):
    symbol = (body.get("symbol") or "").strip().upper()
    if not symbol:
        raise HTTPException(status_code=400, detail='"symbol" is required')

    def str_val(key: str) -> str | None:
        v = body.get(key)
        return v.strip() if isinstance(v, str) and v.strip() else None

    rationale = body.get("rationale")
    if isinstance(rationale, str):
        rationale = [r.strip() for r in rationale.split("\n") if r.strip()]
    elif isinstance(rationale, list):
        rationale = [str(r) for r in rationale if r]
    else:
        rationale = None

    opts = {
        "symbol": symbol,
        "exchange": str_val("exchange"),
        "yahooSymbol": str_val("yahooSymbol"),
        "securityName": str_val("securityName"),
        "advisorName": str_val("advisorName"),
        "sebiRegistration": str_val("sebiRegistration"),
        "reportDate": str_val("reportDate"),
        "tradeHeadline": str_val("tradeHeadline"),
        "entryPriceRange": str_val("entryPriceRange"),
        "stopLoss": str_val("stopLoss"),
        "targets": str_val("targets"),
        "timeHorizon": str_val("timeHorizon"),
        "phone": str_val("phone"),
        "email": str_val("email"),
        "website": str_val("website"),
        "manualPrice": str_val("manualPrice"),
        "companyDescription": str_val("companyDescription"),
        "sector": str_val("sector"),
        "companyWebsite": str_val("companyWebsite"),
        "rationale": rationale,
    }
    # Remove None keys
    opts = {k: v for k, v in opts.items() if v is not None}

    try:
        result = await with_scrape_limit(generate_stock_report_pdf, opts)
        return Response(
            content=result["pdfBuffer"],
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{symbol}_report.pdf"',
                "Cache-Control": "no-store",
                "X-Symbol": symbol,
                "X-Price": result["currentMarketPrice"],
            },
        )
    except HTTPException:
        raise
    except ValueError as e:
        # Bad symbol, no data, delisted, etc. — user-fixable
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
