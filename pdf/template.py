"""
PDF Report HTML Template — Full 5-page design

Page 1: Header + Metadata + Technical Chart + Trade Recommendation
Page 2: Company Profile + Key Financial Metrics + Technical Snapshot
Page 3: Investment Rationale
Page 4: Disclosures & Disclaimers (Part 1)
Page 5: Disclosures & Disclaimers (Part 2) + Signature
"""

from datetime import datetime

SHARED_CSS = """
  @page {
    size: A4;
    margin: 0;
  }

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #0f172a;
    background: #ffffff;
    width: 210mm;
  }

  .page {
    width: 210mm;
    min-height: 297mm;
    padding: 36px 48px 28px;
    position: relative;
    display: flex;
    flex-direction: column;
    page-break-after: always;
    break-after: page;
  }
  .page:last-child { page-break-after: avoid; break-after: avoid; }

  .page-disc-last {
    height: 297mm;
    max-height: 297mm;
    padding: 28px 48px 18px;
    overflow: hidden;
  }
  .page-disc-last .disc-hdr { margin-bottom: 10px; }
  .page-disc-last .disc-section { margin-bottom: 8px; }
  .page-disc-last .disc-section h3 { margin-bottom: 4px; }
  .page-disc-last .disc-section p,
  .page-disc-last .disc-section li {
    font-size: 13px;
    line-height: 1.45;
  }
  .page-disc-last .disc-section ul { margin-top: 2px; padding-left: 16px; }
  .page-disc-last .disc-section ul li { margin-bottom: 1px; }
  .page-disc-last .ftr { padding-top: 6px; font-size: 12px; }

  .hdr {
    text-align: center;
    padding-bottom: 12px;
    border-bottom: 2.5px solid #2563eb;
    margin-bottom: 18px;
  }
  .hdr h1 {
    font-size: 24px; font-weight: 700; color: #0f172a; letter-spacing: .3px;
  }
  .hdr .sebi {
    margin-top: 3px; font-size: 13px; font-weight: 700; color: #64748b;
  }

  .sec-head {
    font-size: 16px; font-weight: 700; color: #2563eb;
    margin-bottom: 6px; padding-bottom: 6px;
    border-bottom: 1px solid #e2e8f0;
  }

  .ftr {
    margin-top: auto;
    border-top: 1px solid #e2e8f0;
    padding-top: 9px;
    text-align: center;
    font-size: 13px; font-weight: 700; color: #64748b;
    flex-shrink: 0;
  }
  .ftr .sep { color: #cbd5e1; margin: 0 4px; }

  .info-row {
    display: flex; align-items: stretch;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #2563eb;
    border-radius: 5px;
    padding: 11px 16px;
    margin-bottom: 18px;
    background: #f8fafc;
  }
  .info-cell { flex: 1; }
  .info-cell + .info-cell {
    border-left: 1px solid #e2e8f0; padding-left: 20px;
  }
  .info-label {
    font-size: 12px; font-weight: 700;
    text-transform: uppercase; letter-spacing: .5px;
    color: #64748b; margin-bottom: 3px;
  }
  .info-value { font-size: 15px; font-weight: 700; color: #0f172a; }

  .chart-wrap {
    border: 1px solid #cbd5e1; border-radius: 6px;
    overflow: hidden; line-height: 0;
    margin-bottom: 18px;
  }
  .chart-wrap img { width: 100%; height: auto; display: block; }

  .trade-box {
    background: #eff6ff;
    border: 1.5px solid #bfcfff;
    border-radius: 8px;
    padding: 16px 20px 14px;
    margin-bottom: 4px;
  }
  .trade-headline {
    text-align: center; font-size: 17px; font-weight: 800;
    color: #0f172a; margin-bottom: 12px;
  }
  .trade-divider {
    border: none; border-top: 1.5px dashed #93c5fd;
    margin-bottom: 12px;
  }
  .trade-grid {
    display: flex; justify-content: space-between; gap: 8px;
  }
  .trade-item { flex: 1; text-align: center; }
  .trade-item-label {
    font-size: 13px; color: #64748b; margin-bottom: 4px; font-weight: 700;
  }
  .trade-item-value { font-size: 16px; font-weight: 700; color: #0f172a; }

  .kv-grid {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 10px;
    margin-bottom: 18px;
  }
  .kv-grid.cols2 { grid-template-columns: 1fr 1fr; }
  .kv-card {
    background: #f1f5f9;
    border-radius: 6px;
    padding: 10px 14px;
  }
  .kv-label {
    font-size: 12px; font-weight: 700; color: #64748b;
    text-transform: uppercase; letter-spacing: .4px; margin-bottom: 3px;
  }
  .kv-value { font-size: 16px; font-weight: 700; color: #0f172a; }

  .p2-kv-card {
    background: #ffffff;
    padding: 10px 16px 12px;
  }
  .p2-kv-label {
    font-size: 11px; color: #64748b; margin-bottom: 4px; font-weight: 700;
  }
  .p2-kv-value {
    font-size: 15px; font-weight: 700; color: #0f172a;
  }

  .sector-row {
    display: flex; gap: 10px; margin-bottom: 18px;
  }
  .sector-cell {
    flex: 1; background: #f1f5f9;
    border-radius: 6px; padding: 9px 14px;
  }
  .sector-cell .kv-label { margin-bottom: 3px; }

  .rationale p {
    font-size: 14.5px; font-weight: 700; line-height: 1.7;
    color: #1e293b; margin-bottom: 12px;
  }
  .rationale p strong { color: #0f172a; }

  .disc-hdr {
    text-align: center; margin-bottom: 18px;
  }
  .disc-hdr h2 {
    font-size: 21px; font-weight: 700; color: #2563eb; margin-bottom: 6px;
  }
  .disc-hdr-line {
    height: 3px;
    background: linear-gradient(90deg, transparent, #2563eb, transparent);
    border-radius: 2px;
  }
  .disc-meta {
    display: grid; grid-template-columns: 1fr 1fr;
    gap: 0;
    border: 1px solid #e2e8f0; border-radius: 5px;
    overflow: hidden; margin-bottom: 16px;
    font-size: 14px;
  }
  .disc-meta-row { display: contents; }
  .disc-meta-label {
    background: #f8fafc; padding: 7px 12px;
    font-weight: 700; color: #475569;
    border-bottom: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
  }
  .disc-meta-value {
    padding: 7px 12px;
    border-bottom: 1px solid #e2e8f0;
  }
  .disc-meta-table {
    width: 100%; border-collapse: collapse;
    margin-bottom: 14px; font-size: 14px;
    border: 1px solid #e2e8f0; border-radius: 5px;
    overflow: hidden;
  }
  .disc-meta-table tr { border-bottom: 1px solid #e2e8f0; }
  .disc-meta-table tr:last-child { border-bottom: none; }
  .dmt-label {
    background: #f8fafc; padding: 7px 14px;
    font-weight: 700; color: #374151;
    width: 200px; vertical-align: top;
    border-right: 1px solid #e2e8f0;
  }
  .dmt-value {
    padding: 7px 14px; font-weight: 700; color: #0f172a;
    vertical-align: top;
  }
  .disc-section { margin-bottom: 14px; }
  .disc-section h3 {
    font-size: 15px; font-weight: 700;
    color: #1e40af; margin-bottom: 6px;
  }
  .disc-section p, .disc-section li {
    font-size: 14px; font-weight: 700; line-height: 1.65; color: #334155;
  }
  .disc-section ul {
    padding-left: 18px; margin-top: 4px;
  }
  .disc-section ul li { margin-bottom: 3px; }

  .signature-block {
    text-align: right; margin-top: 20px;
  }
  .signature-block .sig-for {
    font-size: 14px; font-weight: 700; color: #0f172a; margin-bottom: 4px;
  }
  .signature-block .sig-name {
    font-size: 22px; font-family: 'Dancing Script', Georgia, cursive;
    color: #1e40af; margin-bottom: 2px;
  }
  .signature-block .sig-auth {
    font-size: 13px; font-weight: 700; color: #64748b;
  }

  .page-watermark {
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 100%;
    z-index: 0;
    pointer-events: none;
    overflow: hidden;
  }
  .page-watermark img {
    width: 100%; height: 100%;
    object-fit: cover;
    object-position: center;
    opacity: 0.08;
    display: block;
  }
"""


def _watermark(data: dict) -> str:
    logo = data.get("logoBase64")
    if not logo:
        return ""
    return f'<div class="page-watermark"><img src="data:image/png;base64,{logo}" alt="" /></div>'


def _footer(data: dict) -> str:
    name = data.get("advisorName") or "Krishna Kumar Pathak"
    phone = data.get("phone") or "9883455700"
    email = data.get("email") or "skrishna.sk4@gmail.com"
    website = data.get("website2") or "krishnapathak.com/"
    return f"""<div class="ftr">
    {name}
    <span class="sep">|</span>{phone}
    <span class="sep">|</span>{email}
    <span class="sep">|</span>{website}
  </div>"""


def _header(data: dict) -> str:
    return f"""<div class="hdr">
    <h1>{data['advisorName']}</h1>
    <p class="sebi">SEBI Registration No: {data['sebiRegistration']}</p>
  </div>"""


def _page1(data: dict) -> str:
    return f"""
  <div class="page">
    {_header(data)}

    <div class="info-row">
      <div class="info-cell">
        <div class="info-label">Security</div>
        <div class="info-value">{data['securityName']}</div>
      </div>
      <div class="info-cell">
        <div class="info-label">Report Date</div>
        <div class="info-value">{data['reportDate']}</div>
      </div>
      <div class="info-cell">
        <div class="info-label">Current Market Price</div>
        <div class="info-value">{data['currentMarketPrice']}</div>
      </div>
    </div>

    <div class="sec-head">Technical Chart</div>
    <div class="chart-wrap" style="margin-top:10px">
      <img src="data:image/png;base64,{data['chartBase64']}" alt="Technical Chart" />
    </div>

    <div class="trade-box">
      <div class="trade-headline">{data['tradeHeadline']}</div>
      <hr class="trade-divider" />
      <div class="trade-grid">
        <div class="trade-item">
          <div class="trade-item-label">Entry Price Range</div>
          <div class="trade-item-value">{data['entryPriceRange']}</div>
        </div>
        <div class="trade-item">
          <div class="trade-item-label">Stop Loss</div>
          <div class="trade-item-value">{data['stopLoss']}</div>
        </div>
        <div class="trade-item">
          <div class="trade-item-label">Target(s)</div>
          <div class="trade-item-value">{data['targets']}</div>
        </div>
        <div class="trade-item">
          <div class="trade-item-label">Time Horizon</div>
          <div class="trade-item-value">{data['timeHorizon']}</div>
        </div>
      </div>
    </div>

    {_footer(data)}
  </div>"""


def _page2(data: dict) -> str:
    security_name = data["securityName"]
    company_short = security_name.split("(")[0].strip() if "(" in security_name else security_name

    description = data.get("companyDescription") or (
        f"{security_name} is a leading company. This report provides a technical analysis "
        f"and trade recommendation based on current market data and chart patterns. "
        f"Please refer to the disclosures section for risk information."
    )
    sector = data.get("sector") or "—"
    website = data.get("website") or "—"

    metrics = data.get("financialMetrics") or [
        {"label": "Market Cap (₹ Cr)", "value": "—"},
        {"label": "P/E Ratio (TTM)", "value": "—"},
        {"label": "P/B Ratio (MRQ)", "value": "—"},
        {"label": "Return on Equity (TTM)", "value": "—"},
        {"label": "Profit Margin", "value": "—"},
        {"label": "Debt to Equity (MRQ)", "value": "—"},
    ]

    technical = data.get("technicalSnapshot") or [
        {"label": "52-Week High", "value": "—"},
        {"label": "52-Week Low", "value": "—"},
        {"label": "50-Day Moving Avg.", "value": "—"},
        {"label": "200-Day Moving Avg.", "value": "—"},
    ]

    metrics_html = "".join(
        f"""
      <div class="p2-kv-card">
        <div class="p2-kv-label">{m['label']}</div>
        <div class="p2-kv-value">{m['value']}</div>
      </div>"""
        for m in metrics
    )

    tech_html = "".join(
        f"""
      <div class="p2-kv-card">
        <div class="p2-kv-label">{t['label']}</div>
        <div class="p2-kv-value">{t['value']}</div>
      </div>"""
        for t in technical
    )

    return f"""
  <div class="page">
    {_watermark(data)}
    {_header(data)}

    <div style="color:#2563eb;font-size:15px;font-weight:700;margin-bottom:10px;padding-bottom:6px;border-bottom:1.5px solid #e2e8f0">
      Company Profile - {company_short}
    </div>
    <p style="font-size:13px;font-weight:700;line-height:1.65;color:#1e293b;margin-bottom:14px;text-align:justify">{description}</p>

    <div style="display:flex;gap:12px;margin-bottom:16px">
      <div style="flex:1;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:9px 14px">
        <div style="font-size:12px;font-weight:700;color:#64748b;margin-bottom:3px">Sector</div>
        <div style="font-size:16px;font-weight:700;color:#0f172a">{sector}</div>
      </div>
      <div style="flex:1;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:9px 14px">
        <div style="font-size:12px;font-weight:700;color:#64748b;margin-bottom:3px">Website</div>
        <div style="font-size:15px;font-weight:700;color:#2563eb">{website}</div>
      </div>
    </div>

    <div style="color:#2563eb;font-size:16px;font-weight:700;margin-bottom:8px">Key Financial Metrics</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:1px;background:#e2e8f0;border:1px solid #e2e8f0;border-radius:6px;overflow:hidden;margin-bottom:16px">
      {metrics_html}
    </div>

    <div style="color:#2563eb;font-size:16px;font-weight:700;margin-bottom:8px">Technical Snapshot</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:1px;background:#e2e8f0;border:1px solid #e2e8f0;border-radius:6px;overflow:hidden">
      {tech_html}
    </div>

    {_footer(data)}
  </div>"""


def _page3(data: dict) -> str:
    symbol = data["securityName"]
    entry = data["entryPriceRange"]
    sl = data["stopLoss"]
    tgt = data["targets"]

    paras = data.get("rationale") or [
        f"We initiate coverage on <strong>{symbol}</strong> with a <strong>BUY</strong> recommendation. "
        f"The stock has recently shown strong technical consolidation and is trading near a key support zone, "
        f"making the current levels attractive for initiating fresh positions.",
        f"The recommended entry price range is <strong>{entry}</strong>, with a strict stop-loss at "
        f"<strong>{sl}</strong> on a closing basis. This risk-managed entry limits downside while offering "
        f"a favourable risk-reward ratio.",
        f"Target(s) of <strong>{tgt}</strong> are based on Fibonacci extension levels and recent price action. "
        f"The time horizon of <strong>{data['timeHorizon']}</strong> aligns with current momentum indicators "
        f"and near-term market catalysts.",
        "Technically, the stock is trading above its short-term moving averages and the RSI is in a bullish "
        "zone without being overbought, suggesting further upside potential. Volume analysis supports the bullish bias.",
        "Investors should note that all investments are subject to market risk. Please read the disclosures "
        "section carefully. This report is for informational purposes only and does not constitute investment advice.",
    ]

    paras_html = "".join(f"<p>{p}</p>" for p in paras)

    return f"""
  <div class="page">
    {_watermark(data)}
    {_header(data)}

    <div class="sec-head">Investment Rationale</div>
    <div class="rationale" style="margin-top:12px">{paras_html}</div>

    {_footer(data)}
  </div>"""


def _page4(data: dict) -> str:
    return f"""
  <div class="page">
    {_watermark(data)}
    <div class="disc-hdr">
      <h2>Disclosures &amp; Disclaimers</h2>
      <div class="disc-hdr-line"></div>
    </div>

    <table class="disc-meta-table">
      <tr><td class="dmt-label">Research Analyst Entity:</td><td class="dmt-value">{data['advisorName']}</td></tr>
      <tr><td class="dmt-label">SEBI Registration No.:</td><td class="dmt-value">{data['sebiRegistration']}</td></tr>
      <tr><td class="dmt-label">Registered Address:</td><td class="dmt-value">RS-39/43, 5/3C Golden Park, Sankarpur West, Near Rabindranagar Co-operative, Durgapur, West Bengal - 713206</td></tr>
      <tr><td class="dmt-label">Contact:</td><td class="dmt-value">{data['phone']}</td></tr>
      <tr><td class="dmt-label">Email:</td><td class="dmt-value">{data['email']}</td></tr>
      <tr><td class="dmt-label">Website:</td><td class="dmt-value" style="color:#2563eb">{data['website2']}</td></tr>
      <tr><td class="dmt-label">Report Date:</td><td class="dmt-value">{data['reportDate']}</td></tr>
      <tr><td class="dmt-label">Subject Security/Company:</td><td class="dmt-value">{data['securityName']}</td></tr>
    </table>

    <div class="disc-section">
      <h3>1. Analyst Certification</h3>
      <p style="margin-bottom:5px">I, {data['advisorName']}, Research Analyst, certify that:</p>
      <ul>
        <li>All views expressed in this research report reflect my personal and independent opinions about {data['securityName']}.</li>
        <li>No part of my compensation was, is, or will be, directly or indirectly related to any specific recommendation or views expressed in this report.</li>
      </ul>
    </div>

    <div class="disc-section">
      <h3>2. General Disclaimer</h3>
      <ul>
        <li>This report has been prepared by {data['advisorName']}, a SEBI-registered Research Analyst (Registration No. {data['sebiRegistration']}).</li>
        <li>This report is provided for information purposes only and shall not be construed as investment advice or a solicitation to buy/sell any securities.</li>
        <li>The information herein is obtained from publicly available sources believed to be reliable, but accuracy or completeness is not guaranteed.</li>
        <li>Investments in securities are subject to market risks, including possible loss of principal. Past performance is not indicative of future performance.</li>
        <li>Readers should consult their independent financial adviser before making any investment decision.</li>
        <li>Neither {data['advisorName']}, nor its associates, nor its relatives, accept liability for any losses (direct, indirect, or consequential) arising out of the use of this report.</li>
      </ul>
    </div>

    <div class="disc-section">
      <h3>3. Conflict of Interest Disclosures</h3>
      <ul>
        <li>The Research Analyst, relatives, or associates do not have any financial interest in {data['securityName']}.</li>
        <li>The Research Analyst, relatives, or associates do not hold 1% or more of the equity securities of {data['securityName']}.</li>
        <li>The Research Analyst, relatives, or associates do not have any material conflict of interest at the time of publication of this report.</li>
        <li>The Research Analyst has not served as an officer, director, or employee of {data['securityName']}.</li>
        <li>The Research Analyst/Entity is not engaged in market-making activity for {data['securityName']}.</li>
      </ul>
    </div>

    {_footer(data)}
  </div>"""


def _page5(data: dict) -> str:
    name_parts = data["advisorName"].split()
    for_name = " ".join(name_parts[-2:]).upper() if len(name_parts) >= 2 else data["advisorName"].upper()
    sig_first = name_parts[0] if name_parts else ""

    signature_block = ""
    if data.get("signatureBase64"):
        signature_block = f"""<img src="data:image/png;base64,{data['signatureBase64']}" alt="Signature" style="max-width: 150px; height: auto;" />"""
    else:
        signature_block = f"""<div style="font-size:11px;font-weight:700;color:#0f172a;letter-spacing:.5px">For {for_name}</div>
             <div style="font-size:24px;font-weight:700;font-family:Georgia,'Times New Roman',serif;
                         color:#1e3a8a;font-style:italic;line-height:1.1;padding:2px 0">{sig_first}</div>
             <div style="font-size:9.5px;font-weight:700;color:#1e40af;letter-spacing:.4px;line-height:1.4;text-transform:uppercase">
               SEBI REGISTERED<br/>REG NO. {data['sebiRegistration']}<br/>AUTHORIZED SIGNATORY
             </div>"""

    return f"""
  <div class="page page-disc-last">
    {_watermark(data)}
    <div class="disc-hdr">
      <h2>Disclosures &amp; Disclaimers (Cont.)</h2>
      <div class="disc-hdr-line"></div>
    </div>

    <div class="disc-section">
      <h3>4. Compensation Disclosures</h3>
      <ul>
        <li>The Research Analyst/Entity/associates have not received any compensation from {data['securityName']} in the past 12 months.</li>
        <li>The Research Analyst/Entity has not managed or co-managed any public offering of securities for {data['securityName']} in the past 12 months.</li>
        <li>The Research Analyst/Entity/associates have not received any compensation for investment banking, merchant banking, or brokerage services from {data['securityName']} in the past 12 months.</li>
        <li>The Research Analyst/Entity/associates have not received any compensation for any other services or products from {data['securityName']} in the past 12 months.</li>
        <li>The Research Analyst/Entity/associates have not received any compensation or benefits from third parties in connection with this research report.</li>
      </ul>
    </div>

    <div class="disc-section">
      <h3>5. Client Relationship Disclosure</h3>
      <ul>
        <li>{data['securityName']} is not a client of the Research Analyst/Entity in the past 12 months.</li>
        <li>The Research Analyst/Entity has not provided any investment banking, merchant banking, brokerage, or other services to {data['securityName']} in the past 12 months.</li>
      </ul>
    </div>

    <div class="disc-section">
      <h3>6. Additional Disclosures</h3>
      <ul>
        <li>This report has been prepared independently of any investment banking relationship with the subject company.</li>
        <li>All information used in preparing this report is available in the public domain.</li>
        <li>Technical analysis used in this report is based on publicly available price and volume data.</li>
        <li>Readers are advised to independently verify the data and information presented in this report before making any investment decisions.</li>
        <li>SEBI Registration does not guarantee the quality of research or the accuracy of the predictions made.</li>
      </ul>
    </div>

    <div class="disc-section">
      <h3>7. Risk Disclaimer</h3>
      <p>Investments in equity and equity-related instruments involve a degree of risk and investors should not invest in the equity markets unless they can afford to take the risk of losing their investment. The investment discussed or views expressed may not be suitable for all investors. Investors are advised to independently evaluate particular investments and strategies and to seek the advice of a financial advisor prior to making any investment decision.</p>
      <ul>
        <li>Market risks: The value of investments may go up or down depending on various factors including but not limited to political and economic conditions, broad market factors, and industry or company-specific factors.</li>
        <li>Liquidity risk: It may not always be possible to sell a particular investment at a price that is fair or reasonable.</li>
        <li>Derivative risk: Options and derivative trades mentioned (if any) carry additional risks and are suitable only for sophisticated investors.</li>
      </ul>
    </div>

    <div style="margin-top:18px;display:flex;justify-content:flex-end">
      <div style="text-align:center;min-width:160px;border-top:1.5px solid #cbd5e1;padding-top:10px">
        {signature_block}
      </div>
    </div>

    {_footer(data)}
  </div>"""


def build_report_html(data: dict) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{data['advisorName']} — {data['securityName']} Research Report</title>
  <style>{SHARED_CSS}</style>
</head>
<body>
  {_page1(data)}
  {_page2(data)}
  {_page3(data)}
  {_page4(data)}
  {_page5(data)}
</body>
</html>"""
