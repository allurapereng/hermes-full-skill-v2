#!/usr/bin/env python3
"""server_lab.py — stub lokal untuk /communication-preferences/v3/subscribe (port 8893).

Meniru kontrak: 200 bila emailAddress+subscriptionId ada, 422 bila kurang.
Tidak butuh kunci; tidak menyentuh api.hubapi.com.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORTS = 8893


class H(BaseHTTPRequestHandler):
    def _balas(self, kode, isi):
        badan = json.dumps(isi).encode()
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(badan)))
        self.end_headers()
        self.wfile.write(badan)

    def do_POST(self):
        if self.path.split("?")[0] != "/communication-preferences/v3/subscribe":
            return self._balas(404, {"error": "path tidak dikenal"})
        panjang = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(panjang) or b"{}")
        except json.JSONDecodeError:
            return self._balas(400, {"error": "body bukan JSON"})
        kurang = [k for k in ("emailAddress", "subscriptionId") if not data.get(k)]
        if kurang:
            return self._balas(422, {"error": "field wajib kurang", "kurang": kurang})
        self._balas(200, {"ok": True, "emailAddress": data["emailAddress"],
                          "subscriptionId": data["subscriptionId"],
                          "legalBasis": data.get("legalBasis", "NON_GDPR")})

    def do_GET(self):
        if self.path.startswith("/communication-preferences/v3/status/email/"):
            email = self.path.rsplit("/", 1)[-1]
            return self._balas(200, {"recipient": email, "subscriptionStatuses": []})
        self._balas(404, {"error": "path tidak dikenal"})

    def log_message(self, fmt, *args):
        print("%s %s" % (self.command, self.path), flush=True)


if __name__ == "__main__":
    print(f"lab siap di http://127.0.0.1:{PORTS}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORTS), H).serve_forever()
