#!/usr/bin/env python3
"""Probe DOM lewat CDP: buka URL, tunggu nyata, baca nilai elemen, cetak JSON.

Pakai untuk membuktikan apakah kartu dashboard benar-benar terisi (bukan "memuat...").

  python3 probe_dom.py http://127.0.0.1:8080/panel pp-ts,pp-eq,lv-wallet
  python3 probe_dom.py http://127.0.0.1:8080/panel pp-eq --tunggu 15

Butuh: chrome headless + paket python `websocket-client` (`python3 -m pip install websocket-client`).
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.request

PORT = 9338


def ambil_ws_url(port: int, batas: int = 15) -> str:
    for _ in range(batas):
        try:
            tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3))
            for t in tabs:
                if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                    return t["webSocketDebuggerUrl"]
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit("tidak bisa konek CDP: pastikan chrome hidup dengan --remote-debugging-port")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("ids", help="daftar id dipisah koma, mis. pp-ts,pp-eq")
    ap.add_argument("--tunggu", type=int, default=12, help="detik tunggu nyata setelah navigate")
    ap.add_argument("--port", type=int, default=PORT)
    a = ap.parse_args()
    ids = [x.strip() for x in a.ids.split(",") if x.strip()]

    from websocket import create_connection

    subprocess.Popen([
        "/opt/google/chrome/chrome", "--headless", "--no-sandbox", "--disable-gpu",
        f"--remote-debugging-port={a.port}", f"--user-data-dir=/tmp/cdp-probe-{a.port}", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws = create_connection(ambil_ws_url(a.port), timeout=40)
    n = 0

    def cmd(method, params=None):
        nonlocal n
        n += 1
        ws.send(json.dumps({"id": n, "method": method, "params": params or {}}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == n:
                return m

    cmd("Page.enable")
    cmd("Runtime.enable")
    cmd("Page.navigate", {"url": a.url})
    time.sleep(a.tunggu)

    daftar = json.dumps(ids)
    expr = (
        "(() => { const ids = %s; const out = {};"
        " for (const id of ids) { const e = document.getElementById(id);"
        " out[id] = e ? e.textContent.trim() : 'NO-ELEMENT'; } return JSON.stringify(out); })()" % daftar
    )
    r = cmd("Runtime.evaluate", {"expression": expr, "returnByValue": True})
    nilai = r.get("result", {}).get("result", {}).get("value")
    print(nilai)
    kosong = [k for k, v in json.loads(nilai or "{}").items() if v in ("NO-ELEMENT", "—", "memuat…")]
    ws.close()
    if kosong:
        print("BELUM TERISI:", ", ".join(kosong), file=sys.stderr)
        return 1
    print("semua elemen terisi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
