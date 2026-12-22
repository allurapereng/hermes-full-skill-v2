#!/usr/bin/env python3
"""uji_novnc.py — buktikan noVNC benar-benar tersambung (bukan cuma HTTP 200).

Pakai:
  python3 uji_novnc.py https://<node>.<tailnet>.ts.net:8443 [--socks 127.0.0.1:1055] [--out bukti.png]

Mencetak status noVNC, ukuran kanvas, jumlah piksel non-hitam, galat JS; menyimpan tangkapan layar.
Butuh: playwright + Chrome sistem (executable_path). Tanpa --socks, koneksi langsung ke URL.
"""
import argparse, json, time
from playwright.sync_api import sync_playwright

CHROME = "/opt/google/chrome/chrome"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--socks", default=None)
    ap.add_argument("--out", default="/tmp/novnc-bukti.png")
    ap.add_argument("--wait", type=int, default=7000)
    a = ap.parse_args()

    url = a.base.rstrip("/") + "/vnc.html?autoconnect=true&resize=scale&reconnect=true&path=websockify"
    proxy = {"server": "socks5://" + a.socks} if a.socks else None

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME,
                              args=["--no-sandbox", "--ignore-certificate-errors"],
                              proxy=proxy)
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        galat = []
        pg.on("pageerror", lambda e: galat.append(str(e)[:160]))
        t0 = time.time()
        pg.goto(url, wait_until="domcontentloaded", timeout=45000)
        pg.wait_for_timeout(a.wait)
        info = pg.evaluate("""() => {
            const c = document.querySelector('canvas');
            const st = (document.querySelector('#noVNC_status, .noVNC_status') || {}).textContent || '';
            let px = null;
            if (c) { try {
                const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
                let nz = 0; for (let i=0;i<d.length;i+=4*97) if (d[i]||d[i+1]||d[i+2]) nz++;
                px = {w:c.width, h:c.height, nonblack:nz};
            } catch(e) { px = {err:String(e).slice(0,80)}; } }
            return {judul: document.title, canvas: !!c, piksel: px, status: st.trim()};
        }""")
        pg.screenshot(path=a.out)
        print("  url    :", url)
        print("  detik  :", round(time.time() - t0, 1))
        print("  status :", json.dumps(info, ensure_ascii=False))
        print("  galat  :", galat[:3] or "tidak ada")
        print("  berkas :", a.out)
        b.close()

if __name__ == "__main__":
    main()
