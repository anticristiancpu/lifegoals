#!/usr/bin/env python3
"""Life Goals - server minimale, solo standard library.

Variabili d'ambiente (tutte opzionali):
  PORT          porta HTTP (default 8080)
  DATA_FILE     percorso del file JSON con i dati (default ./data/goals.json)
  APP_USER      utente per la Basic Auth (default "admin")
  APP_PASSWORD  se impostata, l'app chiede utente/password
"""
import base64
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.environ.get("DATA_FILE", os.path.join(HERE, "data", "goals.json"))
PORT = int(os.environ.get("PORT", "8080"))
USER = os.environ.get("APP_USER", "admin")
PASSWORD = os.environ.get("APP_PASSWORD", "")
MAX_BODY = 5 * 1024 * 1024

DEFAULT_DATA = {
    "phases": [
        {"id": "f1", "name": "Fase 1", "period": "", "notes": ""},
    ],
    "categories": [
        {"id": "salute", "name": "Salute", "icon": "💪", "color": "#10b981"},
        {"id": "carriera", "name": "Carriera", "icon": "💼", "color": "#6366f1"},
        {"id": "finanze", "name": "Finanze", "icon": "💰", "color": "#f59e0b"},
        {"id": "relazioni", "name": "Relazioni", "icon": "❤️", "color": "#ec4899"},
        {"id": "crescita", "name": "Crescita personale", "icon": "🧠", "color": "#8b5cf6"},
        {"id": "esperienze", "name": "Viaggi & Esperienze", "icon": "✈️", "color": "#06b6d4"},
    ],
    "goals": [],
}

with open(os.path.join(HERE, "index.html"), "rb") as f:
    INDEX_HTML = f.read()


def read_data():
    try:
        with open(DATA_FILE, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return json.dumps(DEFAULT_DATA, ensure_ascii=False).encode()


def write_data(raw):
    data = json.loads(raw)
    if not isinstance(data, dict) or not all(isinstance(data.get(k), list) for k in ("phases", "categories", "goals")):
        raise ValueError("formato non valido")
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, DATA_FILE)  # scrittura atomica


class Handler(BaseHTTPRequestHandler):
    server_version = "LifeGoals"

    def reply(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def authorized(self):
        if not PASSWORD:
            return True
        header = self.headers.get("Authorization", "")
        if header.startswith("Basic "):
            try:
                user, _, pwd = base64.b64decode(header[6:]).decode().partition(":")
            except Exception:
                user = pwd = ""
            if hmac.compare_digest(user, USER) and hmac.compare_digest(pwd, PASSWORD):
                return True
        self.reply(401, b"Autenticazione richiesta", extra={"WWW-Authenticate": 'Basic realm="Life Goals"'})
        return False

    def path_only(self):
        return self.path.split("?", 1)[0]

    def do_GET(self):
        if not self.authorized():
            return
        path = self.path_only()
        if path in ("/", "/index.html"):
            self.reply(200, INDEX_HTML, "text/html; charset=utf-8")
        elif path == "/api/data":
            self.reply(200, read_data(), "application/json")
        elif path == "/api/export":
            self.reply(200, read_data(), "application/json",
                       {"Content-Disposition": 'attachment; filename="lifegoals-backup.json"'})
        else:
            self.reply(404, b"Not found")

    do_HEAD = do_GET

    def do_PUT(self):
        if not self.authorized():
            return
        if self.path_only() != "/api/data":
            return self.reply(404, b"Not found")
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self.reply(413, b"Troppo grande")
        try:
            write_data(self.rfile.read(length))
        except ValueError as e:
            return self.reply(400, str(e).encode())
        self.reply(204)

    def log_message(self, fmt, *args):
        pass  # niente log per ogni richiesta


if __name__ == "__main__":
    print(f"Life Goals su http://0.0.0.0:{PORT}  (dati: {DATA_FILE})", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
