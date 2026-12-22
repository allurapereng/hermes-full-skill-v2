#!/usr/bin/env python3
"""Kumpulkan error/warning konsol halaman lewat CDP (exception + Log.entryAdded).

Dipakai saat satu kartu dashboard tampak rusak tapi tidak ada error yang terlihat di kode.
Untuk error yang DITELAN catch{}, lihat scripts/probe_dom.py (panggil fungsi pengisi + baca window.__xxErr).

  python3 tangkap_error.py http://127.0.0.1:8080/panel

Butuh: chrome headless + paket python `websocket-client`.
"""
import argparse
import json
import subprocess
import time
import urllib.request

from websocket import create_connection



def ambil_ws_url(port, batas=15):
    for _ in range(batas):
        try:
            tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3))
            for t in tabs:
                if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                    return t["webSocketDebuggerUrl"]
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit("tidak bisa konek CDP")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--port", type=int, default=9335)
    ap.add_argument("--tunggu", type=int, default=18)
    a = ap.parse_args()

    subprocess.Popen([
        "/opt/google/chrome/chrome", "--headless", "--no-sandbox", "--disable-gpu",
        f"--remote-debugging-port={a.port}", f"--user-data-dir=/tmp/cdp-err-{a.port}", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws = create_connection(ambil_ws_url(a.port), timeout=30)
    n = 0

    def send(method, params=None):
        nonlocal n
        n += 1
        ws.send(json.dumps({"id": n, "method": method, "params": params or {}}))

    send("Runtime.enable")
    send("Log.enable")
    send("Page.enable")
    send("Page.navigate", {"url": a.url})

    errs = []
    t0 = time.time()
    while time.time() - t0 < a.tunggu:
        try:
            m = json.loads(ws.recv())
        except Exception:
            break
        if m.get("method") == "Runtime.exceptionThrown":
            d = m["params"]["exceptionDetails"]
            errs.append("EXC: " + str(d.get("exception", {}).get("description") or d.get("text"))[:200])
        elif m.get("method") == "Log.entryAdded":
            e = m["params"]["entry"]
            if e.get("level") in ("error", "warning"):
                errs.append(e["level"].upper() + ": " + e.get("text", "")[:200])
    ws.close()

    print("jumlah error/warning:", len(errs))
    seen = set()
    for e in errs:
        kunci = e[:80]
        if kunci in seen:
            continue
        seen.add(kunci)
        print(" ", e.replace("\n", " ")[:200])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
