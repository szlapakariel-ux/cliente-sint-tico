"""
dashboard/server.py — Servidor del dashboard de monitoreo (sin dependencias extra).

Endpoints:
  GET /           → sirve index.html
  GET /api/chat   → lee live_chat.json
  GET /api/estado → lee current_test.json (sin exponer JWT)
  GET /api/agenda → proxy a /agenda/eventos usando el JWT de current_test.json

Uso:
    python dashboard/server.py
    python dashboard/server.py --port 5050
"""
import json
import argparse
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import httpx

DASHBOARD_DIR = Path(__file__).parent
LIVE_CHAT_PATH    = DASHBOARD_DIR / "live_chat.json"
CURRENT_TEST_PATH = DASHBOARD_DIR / "current_test.json"

# Importar BASE_URL desde config del framework
sys.path.insert(0, str(DASHBOARD_DIR.parent))
try:
    import config as cfg
    BASE_URL = cfg.BASE_URL
except Exception:
    BASE_URL = "https://secretaria.szoluciones.com"


def _leer_json(path: Path, default) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


class DashboardHandler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass  # Silenciar logs de requests

    def _send_json(self, data: dict, status: int = 200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, content_type: str):
        try:
            content = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404)

    def do_GET(self):
        parsed = urlparse(self.path)
        path   = parsed.path.rstrip("/") or "/"

        if path == "/":
            self._send_file(DASHBOARD_DIR / "index.html", "text/html; charset=utf-8")

        elif path == "/api/chat":
            data = _leer_json(
                LIVE_CHAT_PATH,
                {"persona": "—", "status": "Esperando test...", "mensajes": []}
            )
            self._send_json(data)

        elif path == "/api/estado":
            raw  = _leer_json(CURRENT_TEST_PATH, {"activo": False})
            # Nunca exponer el JWT al frontend
            self._send_json({
                "activo":          raw.get("activo", False),
                "persona_nombre":  raw.get("persona_nombre"),
                "persona_id":      raw.get("persona_id"),
                "escenario_nombre": raw.get("escenario_nombre"),
                "inicio":          raw.get("inicio"),
            })

        elif path == "/api/agenda":
            self._handle_agenda()

        else:
            self.send_error(404)

    def _handle_agenda(self):
        estado    = _leer_json(CURRENT_TEST_PATH, {})
        user_jwt  = estado.get("user_jwt")

        if not user_jwt:
            self._send_json({"eventos": [], "error": "No hay test activo", "activo": False})
            return

        hoy   = datetime.now(timezone.utc).date()
        desde = hoy.isoformat()
        hasta = (hoy + timedelta(days=7)).isoformat()

        try:
            resp = httpx.get(
                f"{BASE_URL}/agenda/eventos",
                params={"desde": desde, "hasta": hasta},
                headers={"Authorization": f"Bearer {user_jwt}"},
                timeout=8,
            )
            if resp.status_code == 200:
                raw = resp.json()
                eventos = raw if isinstance(raw, list) else raw.get("data", raw.get("eventos", []))
                self._send_json({"eventos": eventos, "activo": True, "error": None})
            else:
                self._send_json({
                    "eventos": [],
                    "activo": True,
                    "error": f"HTTP {resp.status_code}: {resp.text[:120]}"
                })
        except Exception as e:
            self._send_json({"eventos": [], "activo": True, "error": str(e)})


def run(host: str = "127.0.0.1", port: int = 5000):
    server = ThreadingHTTPServer((host, port), DashboardHandler)
    print(f"\nDashboard: http://{host}:{port}")
    print("   Ctrl+C para detener\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Dashboard detenido")
        server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dashboard de monitoreo — szoluciones")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    run(args.host, args.port)
