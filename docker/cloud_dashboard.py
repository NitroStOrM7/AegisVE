#!/usr/bin/env python3
"""AegisVE Hybrid Cloud SOC Receiver (Azure Container Apps)."""

import collections
import datetime
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "80"))
INGEST_KEY = os.environ.get("AEGIS_INGEST_KEY", "aegis-hybrid-secret-2027")
EVENTS = collections.deque(maxlen=150)

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AegisVE Hybrid Cloud SOC — Azure</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.6.3/dist/chart.umd.min.js"></script>
<style>
  :root { --bg:#0d1117; --panel:#161b22; --border:#30363d; --text:#e6edf3; --muted:#8b949e; --blue:#58a6ff; --green:#3fb950; --red:#f85149; --yellow:#d29922; }
  * { box-sizing:border-box; }
  body { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; background:var(--bg); color:var(--text); margin:0; padding:18px; }
  header { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; border-bottom:1px solid var(--border); padding-bottom:12px; margin-bottom:16px; }
  h1 { margin:0; font-size:18px; color:var(--blue); }
  .pill { padding:4px 10px; border-radius:999px; font-size:12px; font-weight:bold; background:rgba(63,185,80,0.15); color:var(--green); border:1px solid var(--green); }
  .grid { display:grid; grid-template-columns:1.4fr 1fr; gap:16px; margin-bottom:16px; }
  @media (max-width:900px){ .grid { grid-template-columns:1fr; } }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:8px; padding:14px; }
  .card h2 { margin:0 0 10px 0; font-size:12px; color:var(--muted); text-transform:uppercase; }
  #feed { max-height:45vh; overflow-y:auto; font-size:12px; }
  .row { padding:8px 6px; border-bottom:1px solid #21262d; }
  .badge { display:inline-block; padding:2px 6px; border-radius:4px; font-size:11px; font-weight:bold; margin-right:6px; }
  .b-ebpf { background:rgba(88,166,255,0.15); color:var(--blue); }
  .b-soar { background:rgba(210,153,34,0.15); color:var(--yellow); }
  .b-crit { background:rgba(248,81,73,0.2); color:var(--red); }
  pre { margin:4px 0 0 0; color:var(--muted); white-space:pre-wrap; word-break:break-all; font-size:11px; }
</style>
</head>
<body>
  <header>
    <div>
      <h1>AEGISVE — HYBRID CLOUD SOC (AZURE CONTAINER APPS)</h1>
      <div style="color:#8b949e;font-size:12px;margin-top:4px;">On-Prem Proxmox eBPF Edge → Azure ACR + Container Apps + Event Grid + Log Analytics</div>
    </div>
    <span class="pill" id="status-pill">● RECEIVER READY</span>
  </header>
  <div class="grid">
    <div class="card"><h2>Live Autoencoder Anomaly Score (Proxmox → Azure)</h2><canvas id="scoreChart" height="105"></canvas></div>
    <div class="card"><h2>Latest XAI Feature Attribution (%)</h2><canvas id="xaiChart" height="105"></canvas></div>
  </div>
  <div class="card">
    <h2>Ingested Hybrid Telemetry Stream</h2>
    <div id="feed"><div style="color:#8b949e;padding:10px;">Waiting for telemetry from Proxmox bridge...</div></div>
  </div>
<script>
  const scoreChart = new Chart(document.getElementById('scoreChart'), {
    type: 'line',
    data: { labels: [], datasets: [
      { label: 'Anomaly Score', data: [], borderColor: '#58a6ff', backgroundColor: 'rgba(88,166,255,0.12)', fill: true, tension: 0.25 },
      { label: 'Containment (30.0)', data: [], borderColor: '#f85149', borderDash: [6,4], pointRadius: 0 }
    ]},
    options: { animation: false, scales: { x: { ticks: { color: '#8b949e' } }, y: { beginAtZero: true, suggestedMax: 35, ticks: { color: '#8b949e' } } } }
  });
  const xaiChart = new Chart(document.getElementById('xaiChart'), {
    type: 'bar',
    data: { labels: ['unique_dst_ports','syn_ratio','avg_pkt_size','pkt_rate'], datasets: [{ data: [0,0,0,0], backgroundColor: ['#f85149','#d29922','#58a6ff','#bc8cff'] }] },
    options: { indexAxis: 'y', animation: false, scales: { x: { beginAtZero: true, max: 100 }, y: { ticks: { color: '#e6edf3' } } }, plugins: { legend: { display: false } } }
  });
  async function poll() {
    try {
      const res = await fetch('/api/events');
      const items = await res.json();
      document.getElementById('status-pill').textContent = `● ${items.length} EVENTS INGESTED`;
      const scored = items.filter(i => Number(i.score) > 0).slice(0, 35).reverse();
      scoreChart.data.labels = scored.map(i => i.time || '');
      scoreChart.data.datasets[0].data = scored.map(i => Number(i.score));
      scoreChart.data.datasets[1].data = scored.map(() => 30);
      scoreChart.update();
      const withXai = items.find(i => i.xai && Object.keys(i.xai).length);
      if (withXai) {
        const entries = Object.entries(withXai.xai).sort((a,b) => b[1]-a[1]).slice(0,6);
        xaiChart.data.labels = entries.map(e => e[0]);
        xaiChart.data.datasets[0].data = entries.map(e => Number(e[1]));
        xaiChart.update();
      }
      document.getElementById('feed').innerHTML = items.slice(0, 80).map(i => {
        const crit = Number(i.score) >= 30 || /CONTAIN|KILL|SNAPSHOT/i.test(i.event || '');
        return `<div class="row">
          <span class="badge ${i.source==='soar'?'b-soar':'b-ebpf'}">${(i.source||'ebpf').toUpperCase()}</span>
          ${crit ? '<span class="badge b-crit">CONTAINMENT</span>' : ''}
          <b>${i.event || 'EVENT'}</b> ${i.score ? `| Score: <b>${i.score}</b>` : ''} <span style="color:#8b949e">(${i.received_at||''})</span>
          <pre>${JSON.stringify(i.raw || i)}</pre>
        </div>`;
      }).join('') || '<div style="color:#8b949e;padding:10px;">Waiting for telemetry from Proxmox bridge...</div>';
    } catch (e) {}
  }
  poll();
  setInterval(poll, 3000);
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/events":
            self.send_json(list(EVENTS))
        elif self.path == "/health":
            self.send_json({"status": "ok", "events": len(EVENTS)})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/ingest":
            self.send_error(404)
            return
        if self.headers.get("X-Aegis-Key") != INGEST_KEY:
            self.send_json({"error": "unauthorized"}, 401)
            return
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        payload["received_at"] = datetime.datetime.utcnow().strftime("%H:%M:%SZ")
        EVENTS.appendleft(payload)
        print(json.dumps({"aegis_cloud_ingest": payload}), flush=True)
        self.send_json({"ok": True})

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
