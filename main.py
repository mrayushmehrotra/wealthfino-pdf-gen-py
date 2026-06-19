"""
WealthFino PDF Generator — Python entry point

Starts the FastAPI server with:
  - TradingView chart screenshots (via QuickChart.io)
  - Yahoo Finance data scraping (via yfinance)
  - PDF report generation UI at GET /
"""

import os
import uvicorn

from api.server import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    print(f"""
🚀  WealthFino PDF Generator  v2.0 (Python)
    http://localhost:{port}

  Chart (TradingView PNG via QuickChart.io):
    GET /chart/:symbol              -> PNG image
    GET /chart/:symbol/base64       -> base64 JSON
    GET /chart/:symbol/info         -> file path JSON

  Quote (Yahoo Finance data):
    GET /quote/:symbol              -> {{ currentPrice, marketCap, peRatio, weekRange52 }}

  POST /pdf  (Full report with chart + data + trade details)
    """)
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
