"""Atrapa usługi reputacji adresów na 127.0.0.1:8765 (odtworzony program).

GET /v1/ip/<adres> z nagłówkiem X-API-Key -> {"address": ..., "verdict": ...}
401 przy złym kluczu; 429 z nagłówkiem Retry-After po przekroczeniu limitu
(2 zapytania na 5 s), wzorem prawdziwych usług (np. VirusTotal).
"""
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 8765
API_KEY = "lab12-demo-klucz"
LIMIT, WINDOW = 2, 5.0
VERDICTS = {"203.0.113.77": "złośliwy", "198.51.100.23": "podejrzany"}

_lock = threading.Lock()
_window = {"start": 0.0, "count": 0}


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, headers=()):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("X-API-Key") != API_KEY:
            return self.reply(401, {"error": "zły klucz API"})
        if not self.path.startswith("/v1/ip/"):
            return self.reply(404, {"error": "nieznana ścieżka"})
        with _lock:
            now = time.monotonic()
            if now - _window["start"] >= WINDOW:
                _window.update(start=now, count=0)
            if _window["count"] >= LIMIT:
                wait = math.ceil(WINDOW - (now - _window["start"]))
                return self.reply(429, {"error": "limit zapytań"},
                                  [("Retry-After", str(max(wait, 1)))])
            _window["count"] += 1
        address = self.path.rsplit("/", 1)[-1]
        self.reply(200, {"address": address,
                         "verdict": VERDICTS.get(address, "brak danych")})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"usługa reputacji: http://{HOST}:{PORT}/v1/ip/<adres>")
    print(f"klucz API: {API_KEY}   (export A34_API_KEY={API_KEY})", flush=True)
    try:
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
