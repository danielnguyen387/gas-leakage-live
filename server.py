"""GAS LEAKAGE DETECTION — Cloud Live Relay Server (FastAPI + Uvicorn).

Deploy once to Render.com (free tier) for a permanent HTTPS URL.
The laptop pushes live JPEG frames + JSON telemetry to this server;
any number of judges' phones can scan the permanent QR code and watch live over 4G/5G.
"""
from __future__ import annotations

import base64
import os
import threading
import time
from typing import Any

from flask import Flask, Response, jsonify, request

PUSH_KEY = os.environ.get("PUSH_KEY", "gasleak2026")

# Tiny valid dark placeholder JPEG (1x1) used before the laptop pushes its first frame
_EMPTY_JPG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRof"
    "Hh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwh"
    "MjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAAR"
    "CAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAn/xAAUEAEAAAAAAAAAAAAA"
    "AAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oA"
    "DAMBAAIRAxEAPwCdABmX/9k="
)

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#0a1020">
<title>GAS LEAKAGE DETECTION — AI Live</title>
<style>
  :root {
    --bg: #0a1020;
    --stage: #050810;
    --panel: #0f1829;
    --card: #16213a;
    --line: #2a3a5e;
    --fg: #e8eefc;
    --muted: #8a9bbd;
    --acc: #22d3ee;
    --ok: #34d399;
    --ok-bg: #0e2d27;
    --warn: #fbbf24;
    --warn-bg: #33290d;
    --bad: #f87171;
    --bad-bg: #7f1d1d;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  body {
    background: var(--bg);
    color: var(--fg);
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    line-height: 1.4;
    min-height: 100vh;
    padding-bottom: 18px;
  }
  .wrap { max-width: 1260px; margin: 0 auto; padding: 12px 16px; }
  .topbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px 12px;
    flex-wrap: wrap;
    padding-bottom: 10px; border-bottom: 1px solid var(--line); margin-bottom: 12px;
  }
  .brand { display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1 1 220px; }
  .brand > div { min-width: 0; }
  .logo {
    width: 36px; height: 36px; border-radius: 10px;
    background: #0c2f3b; border: 1px solid var(--line);
    display: grid; place-items: center; flex-shrink: 0;
  }
  .brand h1 { font-size: 15px; font-weight: 700; letter-spacing: 0.2px; line-height: 1.25; }
  .brand p { font-size: 11px; color: var(--muted); line-height: 1.3; }
  .pills { display: flex; align-items: center; gap: 6px; flex-wrap: nowrap; flex-shrink: 0; }
  .pill {
    font-size: 11px; font-weight: 600; padding: 4px 9px; border-radius: 999px;
    background: var(--card); border: 1px solid var(--line); color: var(--fg);
    display: inline-flex; align-items: center; gap: 5px; white-space: nowrap;
  }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--ok); }
  .dot.live { background: #34d399; box-shadow: 0 0 8px #34d399; animation: pulse 1.4s infinite; }
  .dot.off { background: var(--muted); animation: none; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.35} }

  .layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 360px;
    gap: 14px;
    align-items: start;
  }
  @media (max-width: 880px) {
    .layout { grid-template-columns: 1fr; }
    .side-col { order: -1; }
  }
  @media (max-width: 520px) {
    .wrap { padding: 10px 12px; }
    .brand h1 { font-size: 14px; }
    .card .val { font-size: 22px; }
    .card .val.shape { font-size: 18px; }
    .alert-banner { font-size: 14px; padding: 12px 10px; }
  }

  .stage-wrap {
    background: var(--stage);
    border: 2px solid var(--line);
    border-radius: 8px;
    overflow: hidden;
    transition: border-color .2s;
  }
  .stage-wrap.leak { border-color: var(--bad); }
  .stage-bar {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 6px;
    padding: 6px 10px;
    background: #080d1a;
    border-bottom: 1px solid var(--line);
  }
  .hud-tl {
    color: var(--ok); font-size: 11px; font-weight: 600;
    font-family: Consolas, ui-monospace, monospace;
    white-space: nowrap;
  }
  .hud-tr {
    display: flex; align-items: center; gap: 6px; flex-wrap: nowrap;
  }
  .leak-chip {
    display: none;
    background: var(--bad-bg); border: 1px solid var(--bad); color: #fecaca;
    font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 5px;
    white-space: nowrap;
  }
  .leak-chip.show { display: inline-block; }
  .btn-icon {
    background: var(--card); border: 1px solid var(--line);
    color: var(--fg); font-size: 12px; font-weight: 600;
    padding: 3px 8px; border-radius: 6px; cursor: pointer; text-decoration: none;
    line-height: 1.2;
  }
  .btn-icon:active { transform: scale(.96); }
  .stage {
    position: relative;
    width: 100%; background: #000;
    aspect-ratio: 16 / 10; display: flex; align-items: center; justify-content: center;
  }
  .stage img { width: 100%; height: 100%; object-fit: contain; display: block; }
  .offline-msg {
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    background: rgba(5,8,16,0.86); color: var(--muted); font-size: 13px; text-align: center; padding: 16px;
  }
  .offline-msg.hidden { display: none; }
  .stage-foot {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 5px 10px; background: #080d1a; border-top: 1px solid var(--line);
    font-size: 11px; color: var(--muted);
  }

  .chart-card {
    background: var(--stage); border: 1px solid var(--line); border-radius: 8px;
    padding: 8px 10px 6px; margin-top: 12px;
  }
  .chart-head {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 4px;
  }
  .chart-head span {
    font-size: 11px; font-weight: 700; letter-spacing: .3px;
    text-transform: uppercase; color: var(--muted);
  }
  .chart-head strong {
    font-size: 11px; color: var(--acc); font-family: Consolas, ui-monospace, monospace;
  }
  canvas#trend { width: 100%; height: 78px; display: block; }

  .side-col { display: flex; flex-direction: column; gap: 12px; }

  .alert-banner {
    padding: 15px 14px; border-radius: 8px;
    border: 1px solid var(--line); background: var(--card); color: var(--muted);
    font-size: 16px; font-weight: 800; text-align: center; letter-spacing: .3px;
    transition: background .2s, border-color .2s, color .2s;
  }
  .alert-banner.ok { background: var(--ok-bg); border-color: var(--ok); color: var(--ok); }
  .alert-banner.warn { background: var(--warn-bg); border-color: var(--warn); color: var(--warn); }
  .alert-banner.leak {
    background: var(--bad-bg); border-color: var(--bad); color: #fecaca;
    animation: alertPulse 1.3s infinite;
  }
  @keyframes alertPulse { 0%,100%{box-shadow:0 0 0 0 rgba(248,113,113,.35)} 50%{box-shadow:0 0 16px 2px rgba(248,113,113,.45)} }

  .card {
    background: var(--card); border: 1px solid var(--line); border-radius: 8px;
    padding: 14px 16px; border-left: 4px solid var(--acc);
  }
  .card.ok-bar { border-left-color: var(--ok); }
  .card.warn-bar { border-left-color: var(--warn); }
  .card.bad-bar { border-left-color: var(--bad); }
  .card .lbl {
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .4px; color: var(--muted); margin-bottom: 6px;
  }
  .card .val { font-size: 26px; font-weight: 800; color: var(--fg); line-height: 1.2; word-break: break-word; }
  .card .val.shape { font-size: 20px; }
  .card .sub { font-size: 12px; color: var(--muted); margin-top: 8px; white-space: pre-line; line-height: 1.45; }
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div class="brand">
      <div class="logo">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#22d3ee" stroke-width="2">
          <circle cx="9" cy="16" r="4"/>
          <circle cx="16" cy="10" r="3"/>
          <circle cx="10" cy="6" r="2"/>
        </svg>
      </div>
      <div>
        <h1>GAS LEAKAGE DETECTION</h1>
        <p>Giám sát &amp; cảnh báo rò rỉ khí trực tiếp (AI Live)</p>
      </div>
    </div>
    <div class="pills">
      <span class="pill"><span id="liveDot" class="dot off"></span><span id="connTxt">CHỜ TÍN HIỆU</span></span>
      <span class="pill">👁 <span id="viewers">1</span></span>
    </div>
  </div>

  <div class="layout">
    <div class="main-col">
      <div class="stage-wrap" id="stageBox">
        <div class="stage-bar">
          <span class="hud-tl" id="hudMode">• LIVE AI</span>
          <div class="hud-tr">
            <span class="leak-chip" id="leakChip">⚠ RÒ RỈ KHÍ</span>
            <a class="btn-icon" href="/snapshot.jpg" download="gas_leak_snapshot.jpg" title="Lưu ảnh">📸</a>
            <button class="btn-icon" onclick="toggleFull()" title="Toàn màn hình">⛶</button>
          </div>
        </div>
        <div class="stage">
          <img id="streamImg" src="/stream.mjpg" alt="Camera trực tiếp">
          <div class="offline-msg" id="offlineMsg">Đang chờ máy trạm phát luồng camera trực tiếp…</div>
        </div>
        <div class="stage-foot">
          <span id="srcName">Camera</span>
          <span id="clockTxt">--:--:--</span>
        </div>
      </div>

      <div class="chart-card">
        <div class="chart-head">
          <span>SỐ BÓNG THEO THỜI GIAN</span>
          <strong id="chartNow"></strong>
        </div>
        <canvas id="trend" width="800" height="90"></canvas>
      </div>
    </div>

    <div class="side-col">
      <div id="alertBox" class="alert-banner">Đang đồng bộ dữ liệu…</div>

      <div class="card" id="cFlow">
        <div class="lbl">LƯU LƯỢNG KHÍ (L/MIN)</div>
        <div class="val" id="vFlow">—</div>
        <div class="sub" id="sFlow"></div>
      </div>

      <div class="card">
        <div class="lbl">LOẠI BÓNG CHỦ ĐẠO (HÌNH DẠNG)</div>
        <div class="val shape" id="vShape">—</div>
        <div class="sub" id="sShape"></div>
      </div>
    </div>
  </div>
</div>

<script>
const $ = id => document.getElementById(id);
const cid = Math.random().toString(36).slice(2, 10);
let failCount = 0;

function toggleFull() {
  const el = $('stageBox');
  if (!document.fullscreenElement) {
    (el.requestFullscreen || el.webkitRequestFullscreen || (() => {})).call(el);
  } else {
    (document.exitFullscreen || document.webkitExitFullscreen || (() => {})).call(document);
  }
}

function reloadStream() {
  $('streamImg').src = '/stream.mjpg?cid=' + cid + '&t=' + Date.now();
}

$('streamImg').addEventListener('error', () => {
  setTimeout(reloadStream, 2000);
});

document.addEventListener('visibilitychange', () => {
  if (!document.hidden) reloadStream();
});

function drawChart(points) {
  const c = $('trend');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.clearRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(138,155,189,0.14)';
  ctx.lineWidth = 1;
  for (let i = 1; i <= 2; i++) {
    const y = (H / 3) * i;
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  if (!points || points.length < 2) return;
  const maxV = Math.max(1, ...points) * 1.15;
  const step = W / Math.max(points.length - 1, 1);

  const grad = ctx.createLinearGradient(0, 0, 0, H);
  grad.addColorStop(0, 'rgba(34,211,238,0.32)');
  grad.addColorStop(1, 'rgba(34,211,238,0.0)');

  ctx.beginPath();
  points.forEach((v, i) => {
    const x = i * step;
    const y = H - 6 - (v / maxV) * (H - 14);
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.strokeStyle = '#22d3ee';
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath();
  ctx.fillStyle = grad;
  ctx.fill();

  const last = points[points.length - 1];
  $('chartNow').textContent = last + ' bóng';
}

async function pollState() {
  try {
    const res = await fetch('/api/state?cid=' + cid, { cache: 'no-store' });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const d = await res.json();
    failCount = 0;

    if (d.online) {
      $('connTxt').textContent = 'TRỰC TIẾP';
      $('liveDot').className = 'dot live';
      $('offlineMsg').className = 'offline-msg hidden';
    } else {
      $('connTxt').textContent = 'CHỜ MÁY TRẠM';
      $('liveDot').className = 'dot off';
      $('offlineMsg').className = 'offline-msg';
    }

    $('viewers').textContent = d.viewers || 1;
    $('srcName').textContent = d.source || 'Camera';
    $('hudMode').textContent = d.hud || '• LIVE AI';
    if (d.clock) $('clockTxt').textContent = d.clock;

    const isLeak = d.level === 'leak';
    $('stageBox').className = 'stage-wrap' + (isLeak ? ' leak' : '');
    $('leakChip').className = 'leak-chip' + (isLeak ? ' show' : '');

    const ab = $('alertBox');
    ab.textContent = d.alert_text || 'Đang chờ dữ liệu…';
    ab.className = 'alert-banner ' + (d.level || '');

    const cf = $('cFlow');
    cf.className = 'card ' + (isLeak ? 'bad-bar' : d.level === 'warn' ? 'warn-bar' : d.level === 'ok' ? 'ok-bar' : '');

    $('vFlow').textContent = d.flow_val || '—';
    $('sFlow').textContent = d.flow_sub || '';
    $('vShape').textContent = d.shape_val || '—';
    $('sShape').textContent = d.shape_sub || '';

    drawChart(d.history || []);
  } catch (e) {
    failCount++;
    if (failCount >= 4) {
      $('connTxt').textContent = 'MẤT KẾT NỐI';
      $('liveDot').className = 'dot off';
    }
  } finally {
    setTimeout(pollState, 700);
  }
}

pollState();
</script>
</body>
</html>
"""


class RelayState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
        self.jpeg: bytes = _EMPTY_JPG
        self.frame_seq: int = 0
        self.last_push_t: float = 0.0
        self.stream_viewers: int = 0
        self.clients: dict[str, float] = {}
        self.state: dict[str, Any] = {
            "level": "",
            "alert_text": "Đang chờ máy trạm bắt đầu phát trực tiếp…",
            "flow_val": "—",
            "flow_sub": "",
            "shape_val": "—",
            "shape_sub": "",
            "source": "GAS LEAKAGE DETECTION",
            "hud": "• LIVE AI",
            "history": [],
        }

    def touch_client(self, cid: str) -> None:
        if not cid:
            return
        with self.lock:
            self.clients[cid] = time.monotonic()

    def viewer_count(self) -> int:
        now = time.monotonic()
        with self.lock:
            stale = [k for k, t in self.clients.items() if now - t > 8.0]
            for k in stale:
                self.clients.pop(k, None)
            return max(len(self.clients), self.stream_viewers)

    def is_online(self) -> bool:
        with self.lock:
            return self.frame_seq > 0 and (time.monotonic() - self.last_push_t) < 8.0


relay = RelayState()
app = Flask(__name__)


def _authorized() -> bool:
    return (not PUSH_KEY) or (request.headers.get("X-Push-Key", "") == PUSH_KEY)


@app.get("/health")
def health():
    return jsonify({"ok": True, "online": relay.is_online(), "viewers": relay.viewer_count()})


@app.get("/")
def index():
    return Response(DASHBOARD_HTML, mimetype="text/html; charset=utf-8", headers={"Cache-Control": "no-store"})


@app.post("/api/frame")
def push_frame():
    if not _authorized():
        return jsonify({"error": "Invalid push key"}), 403
    data = request.get_data(cache=False)
    if len(data) < 100 or len(data) > 2_000_000:
        return jsonify({"error": "Invalid JPEG payload"}), 400
    seq_hdr = request.headers.get("X-Frame-Seq", "")
    try:
        in_seq = int(seq_hdr) if seq_hdr else 0
    except ValueError:
        in_seq = 0
    with relay.cond:
        # Drop stale out-of-order frames from parallel uploaders (allow reset if seq restarted)
        if in_seq > 0 and in_seq < relay.frame_seq and (relay.frame_seq - in_seq) < 1000:
            return jsonify({"ok": True, "dropped": True, "viewers": relay.viewer_count()})
        relay.jpeg = data
        relay.frame_seq = in_seq if in_seq > 0 else (relay.frame_seq + 1)
        relay.last_push_t = time.monotonic()
        relay.cond.notify_all()
    return jsonify({"ok": True, "viewers": relay.viewer_count()})


@app.post("/api/state")
def push_state():
    if not _authorized():
        return jsonify({"error": "Invalid push key"}), 403
    payload = request.get_json(silent=True)
    if isinstance(payload, dict):
        with relay.lock:
            relay.state.update(payload)
            relay.last_push_t = time.monotonic()
    return jsonify({"ok": True, "viewers": relay.viewer_count()})


@app.get("/api/state")
def get_state():
    relay.touch_client(request.args.get("cid", ""))
    viewers = relay.viewer_count()
    online = relay.is_online()
    with relay.lock:
        out = dict(relay.state)
    out["online"] = online
    out["viewers"] = viewers
    out["clock"] = time.strftime("%H:%M:%S")
    resp = jsonify(out)
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.get("/frame.jpg")
@app.get("/snapshot.jpg")
def get_snapshot():
    relay.touch_client(request.args.get("cid", ""))
    with relay.lock:
        jpg = relay.jpeg
    return Response(
        jpg,
        mimetype="image/jpeg",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
    )


@app.get("/stream.mjpg")
def stream_mjpg():
    relay.touch_client(request.args.get("cid", ""))

    def gen():
        with relay.lock:
            relay.stream_viewers += 1
        last_seq = -1
        try:
            while True:
                with relay.cond:
                    if relay.frame_seq == last_seq:
                        relay.cond.wait(timeout=2.0)
                    jpg = relay.jpeg
                    last_seq = relay.frame_seq
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n"
                    b"Content-Length: " + str(len(jpg)).encode("ascii") + b"\r\n\r\n"
                    + jpg
                    + b"\r\n"
                )
        finally:
            with relay.lock:
                relay.stream_viewers = max(0, relay.stream_viewers - 1)

    return Response(
        gen(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, threaded=True)
