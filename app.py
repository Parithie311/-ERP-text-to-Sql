"""Web dashboard + Text-to-SQL UI. Python standard library only.

Run:  python3 app.py   then open http://127.0.0.1:8000
"""

import html
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, quote, urlparse

from erp_text2sql.dashboard import dashboard_data
from erp_text2sql.engine import Engine
from erp_text2sql.translator import EXAMPLES, UnsupportedQuestion

ENGINE = Engine()

CSS = """
*{box-sizing:border-box} body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
background:#0f172a;color:#e2e8f0}
.wrap{max-width:1180px;margin:0 auto;padding:28px 18px 48px}
header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
h1{font-size:28px;margin:0} .sub{color:#94a3b8;margin-top:4px}
.badge{background:#1e293b;border:1px solid #334155;padding:6px 12px;border-radius:999px;color:#7dd3fc}
.ask{display:flex;gap:10px;margin:22px 0 10px}
.ask input{flex:1;padding:14px 16px;border-radius:12px;border:1px solid #334155;background:#111c33;color:#fff;font-size:16px}
.ask button{padding:14px 22px;border:0;border-radius:12px;background:linear-gradient(135deg,#38bdf8,#818cf8);
color:#0b1220;font-weight:700;font-size:16px;cursor:pointer}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:22px}
.chip{color:#bae6fd;text-decoration:none;background:#16233f;border:1px solid #2b3d5f;
padding:6px 11px;border-radius:999px;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.card{background:linear-gradient(160deg,#16233f,#111c33);border:1px solid #263654;border-radius:16px;padding:18px}
.kpi .label{color:#94a3b8;font-size:13px;text-transform:uppercase;letter-spacing:.06em}
.kpi .value{font-size:28px;font-weight:800;margin:6px 0 2px}
.kpi .sub{color:#7dd3fc;font-size:13px}
h2{font-size:18px;margin:0 0 14px}
.bar-row{display:grid;grid-template-columns:170px 1fr 110px;gap:10px;align-items:center;margin:9px 0;font-size:14px}
.bar{height:14px;background:#1e293b;border-radius:999px;overflow:hidden}
.fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#38bdf8,#34d399)}
.fill.violet{background:linear-gradient(90deg,#818cf8,#e879f9)}
.fill.amber{background:linear-gradient(90deg,#fbbf24,#fb7185)}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:8px 10px;border-bottom:1px solid #263654;text-align:left}
th{color:#7dd3fc} .sql{background:#0b1220;border:1px solid #263654;border-radius:12px;
padding:14px;overflow-x:auto;color:#a5f3fc;font-family:ui-monospace,monospace;font-size:13px}
.section{margin-top:16px} .insight{color:#6ee7b7;font-weight:600}
@media(max-width:640px){.bar-row{grid-template-columns:110px 1fr 84px}}
"""


def money(value):
    return f"₹{value:,}" if isinstance(value, (int, float)) else str(value)


def bars(rows, label_key, value_key, css_class="", fmt=money):
    if not rows:
        return "<p>No data.</p>"
    top = max(abs(r[value_key]) for r in rows) or 1
    out = []
    for r in rows:
        pct = round(100 * abs(r[value_key]) / top, 1)
        out.append(
            f"<div class='bar-row'><span>{html.escape(str(r[label_key]))}</span>"
            f"<div class='bar'><div class='fill {css_class}' style='width:{pct}%'></div></div>"
            f"<strong>{html.escape(fmt(r[value_key]))}</strong></div>"
        )
    return "".join(out)


def table(rows, columns):
    head = "".join(f"<th>{html.escape(c.replace('_', ' ').title())}</th>" for c in columns)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(
            f"<td>{html.escape(money(r[c]) if 'revenue' in c or 'profit' in c else str(r[c]))}</td>"
            for c in columns
        ) + "</tr>"
    return f"<table><tr>{head}</tr>{body}</table>"


def render(question: str) -> str:
    data = dashboard_data(ENGINE)
    chips = "".join(
        f"<a class='chip' href='/?q={quote(e)}'>{html.escape(e)}</a>" for e in EXAMPLES
    )
    kpis = "".join(
        f"<div class='card kpi'><div class='label'>{html.escape(k['label'])}</div>"
        f"<div class='value'>{html.escape(k['value'])}</div>"
        f"<div class='sub'>{html.escape(k['sub'])}</div></div>"
        for k in data["kpis"]
    )

    result = ""
    if question:
        try:
            answer = ENGINE.ask(question)
            rows = [dict(zip(answer.columns, row)) for row in answer.rows]
            result = (
                "<div class='card section'><h2>Your question</h2>"
                f"<p>{html.escape(question)}</p>"
                f"<div class='sql'>{html.escape(answer.sql)}</div>"
                f"<p>{html.escape(answer.explanation)}</p>"
                + table(rows, answer.columns)
                + f"<p class='insight'>Insight: {html.escape(answer.insight)}</p></div>"
            )
        except UnsupportedQuestion as exc:
            result = f"<div class='card section'><p>{html.escape(str(exc)).replace(chr(10), '<br>')}</p></div>"

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ERP Text-to-SQL Dashboard</title><style>{CSS}</style></head><body>
<div class="wrap">
<header><div><h1>ERP Text-to-SQL Dashboard</h1>
<div class="sub">Ask in plain English. Get SQL, results and insights — across employees, branches and products.</div></div>
<div class="badge">Read-only • Safe SELECT only</div></header>

<form class="ask" method="get">
<input name="q" value="{html.escape(question)}" placeholder="Which branch made the most profit?">
<button type="submit">Ask</button></form>
<div class="chips">{chips}</div>

{result}

<div class="grid section">{kpis}</div>

<div class="grid section">
  <div class="card"><h2>Profit by Branch</h2>{bars(data['branch_profit'], 'branch', 'profit')}</div>
  <div class="card"><h2>Profit by Product</h2>{bars(data['product_profit'], 'product', 'total_profit', 'violet')}</div>
</div>

<div class="grid section">
  <div class="card"><h2>Employee Attendance (%)</h2>
  {bars(data['attendance'], 'name', 'attendance_percent', 'amber', lambda v: f'{v}%')}</div>
  <div class="card"><h2>Employee Output — Revenue Generated</h2>
  {bars(data['output'], 'name', 'revenue_generated')}</div>
</div>

<div class="card section"><h2>Top Employee Performance</h2>
{table(data['performance'], ['name', 'department', 'role', 'rating', 'tasks_completed'])}</div>

<div class="card section"><h2>Branch Financials</h2>
{table(data['branch_profit'], ['branch', 'city', 'revenue', 'expenses', 'profit', 'profit_margin_percent'])}</div>
</div></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        question = parse_qs(parsed.query).get("q", [""])[0]
        if parsed.path == "/api/ask":
            try:
                answer = ENGINE.ask(question)
                payload = {"question": question, "sql": answer.sql,
                           "explanation": answer.explanation, "columns": answer.columns,
                           "rows": answer.rows, "insight": answer.insight}
                status = 200
            except UnsupportedQuestion as exc:
                payload = {"error": str(exc), "examples": EXAMPLES}
                status = 400
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
        else:
            body = render(question).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
