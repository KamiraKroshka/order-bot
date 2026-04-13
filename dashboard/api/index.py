from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

from app.config import settings
from app.supabase_sync import fetch_dashboard_aggregates


app = FastAPI(title="Orders Dashboard")


@app.get("/api/stats")
def api_stats() -> JSONResponse:
    settings.validate_supabase()
    return JSONResponse(fetch_dashboard_aggregates())


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    settings.validate_supabase()
    html = f"""<!doctype html>
<html lang='ru'>
<head>
  <meta charset='utf-8' />
  <meta name='viewport' content='width=device-width,initial-scale=1' />
  <title>Orders Dashboard</title>
  <script src='https://cdn.jsdelivr.net/npm/chart.js'></script>
  <style>
    body {{ font-family: Inter, Arial, sans-serif; margin: 0; background: #0f172a; color: #e2e8f0; }}
    .wrap {{ max-width: 1100px; margin: 0 auto; padding: 32px 20px; }}
    .cards {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-bottom: 24px; }}
    .card {{ background: #111827; border-radius: 18px; padding: 20px; box-shadow: 0 10px 30px rgba(0,0,0,.25); }}
    .title {{ font-size: 14px; opacity: .75; margin-bottom: 8px; }}
    .value {{ font-size: 32px; font-weight: 700; }}
    .chart-card {{ background: #111827; border-radius: 18px; padding: 20px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 24px; background: #111827; border-radius: 18px; overflow: hidden; }}
    th, td {{ padding: 12px 14px; text-align: left; border-bottom: 1px solid rgba(255,255,255,.06); }}
    th {{ font-size: 13px; opacity: .8; }}
    @media (max-width: 900px) {{ .cards {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <div class='wrap'>
    <h1>Дашборд заказов</h1>
    <div class='cards'>
      <div class='card'><div class='title'>Всего заказов</div><div class='value' id='ordersCount'>—</div></div>
      <div class='card'><div class='title'>Оборот</div><div class='value' id='revenue'>—</div></div>
      <div class='card'><div class='title'>Заказы > {settings.high_value_threshold:.0f} ₸</div><div class='value' id='highValueCount'>—</div></div>
    </div>
    <div class='chart-card'><canvas id='ordersChart' height='110'></canvas></div>
    <table>
      <thead><tr><th>Дата</th><th>Кол-во</th><th>Выручка</th></tr></thead>
      <tbody id='dailyRows'></tbody>
    </table>
  </div>
<script>
async function loadStats() {{
  const response = await fetch('/api/stats');
  const data = await response.json();
  document.getElementById('ordersCount').textContent = data.summary.orders_count;
  document.getElementById('revenue').textContent = new Intl.NumberFormat('ru-RU').format(data.summary.total_revenue) + ' ₸';
  document.getElementById('highValueCount').textContent = data.summary.high_value_count;
  const labels = data.daily.map(x => x.date);
  const values = data.daily.map(x => x.orders_count);
  const revenue = data.daily.map(x => x.revenue);
  const rows = document.getElementById('dailyRows');
  rows.innerHTML = data.daily.map(row => `
    <tr>
      <td>${{row.date}}</td>
      <td>${{row.orders_count}}</td>
      <td>${{new Intl.NumberFormat('ru-RU').format(row.revenue)}} ₸</td>
    </tr>
  `).join('');
  new Chart(document.getElementById('ordersChart'), {{
    type: 'line',
    data: {{
      labels,
      datasets: [
        {{ label: 'Количество заказов', data: values, borderWidth: 2, tension: 0.25 }},
        {{ label: 'Выручка', data: revenue, borderWidth: 2, tension: 0.25, yAxisID: 'y1' }}
      ]
    }},
    options: {{ responsive: true, interaction: {{ mode: 'index', intersect: false }}, scales: {{ y: {{ beginAtZero: true }}, y1: {{ beginAtZero: true, position: 'right' }} }} }}
  }});
}}
loadStats();
</script>
</body>
</html>"""
    return HTMLResponse(html)
