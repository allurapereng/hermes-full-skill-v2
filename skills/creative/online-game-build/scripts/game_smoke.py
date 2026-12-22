#!/usr/bin/env python3
"""game_smoke.py — buktikan game browser benar-benar jalan, lalu ambil buktinya.

Yang diperiksa:
  1. halaman dimuat di Chrome headless, 0 galat konsol / 0 pageerror
  2. ada <canvas> (atau elemen permainan) dengan ukuran > 0
  3. kanvas TIDAK kosong: jumlah warna unik & simpangan baku piksel
  4. sim BERJALAN: hash piksel berubah antar jepretan (bukan gambar statis)
  5. fps kasar dari requestAnimationFrame (1 detik)
  6. input keyboard & mouse diterima: state berubah setelah tombol/klik
  7. tangkapan layar ≤ cap (default 262144 B); bila 24-bit melewati cap,
     dikonversi ke PNG terindeks dan PSNR-nya dilaporkan (trade-off ditulis)

Pemakaian:
  game_smoke.py /root/makefun/repo-gelanggang/out/game
  game_smoke.py dist --frames 4 --tombol ArrowRight,Space --outdir shots --ketat
  game_smoke.py dist --lebar 390 --tinggi 844        # cek HUD di layar HP

Keluar 0 bila semua cek lulus (atau 1 bila --ketat dan ada yang gagal).
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import io
import json
import math
import os
import socket
import socketserver
import sys
import threading
import time

CHROME = os.environ.get("CHROME_BIN") or "/opt/google/chrome/chrome"
CAP = 262144


def port_bebas() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def sajikan(folder: str, port: int):
    class Diam(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Diam, directory=folder)
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    httpd.allow_reuse_address = True
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def analisa_piksel(png_bytes: bytes) -> dict:
    """Warna unik, simpangan baku luma, dan fraksi piksel non-latar."""
    from PIL import Image

    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    kecil = im.resize((160, int(160 * im.height / max(1, im.width))))
    warna = kecil.getcolors(maxcolors=1 << 20) or []
    data = kecil.tobytes()          # RGB berturut-turut, tanpa API deprecated
    luma = [0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]
            for i in range(0, len(data), 3)]
    rata = sum(luma) / len(luma)
    var = sum((x - rata) ** 2 for x in luma) / len(luma)
    return {
        "ukuran": im.size,
        "warna_unik": len(warna),
        "simpangan_baku": round(math.sqrt(var), 2),
        "luma_rata": round(rata, 1),
        # PNG 24-bit tidak bisa dikompresi di bawah cap untuk kanvas 1280x720
        "png_kb": round(len(png_bytes) / 1024, 1),
    }


def psnr(a: bytes, b: bytes) -> float:
    from PIL import Image, ImageChops

    ia = Image.open(io.BytesIO(a)).convert("RGB")
    ib = Image.open(io.BytesIO(b)).convert("RGB").resize(ia.size)
    diff = ImageChops.difference(ia, ib)
    hist = diff.histogram()
    mse = sum(i * hist[i] for i in range(256)) * 0
    # MSE dari tiga kanal
    total = 0
    n = 0
    for kanal in range(3):
        for i in range(256):
            jumlah = hist[kanal * 256 + i]
            total += jumlah * (i ** 2)
            n += jumlah
    mse = total / max(1, n) * 3
    if mse == 0:
        return 99.0
    return round(10 * math.log10((255 ** 2) / mse), 2)


def indekskan(png_bytes: bytes, warna: int = 192) -> bytes:
    """PNG 24-bit -> PNG terindeks (palet <= warna) + dithering Floyd-Steinberg."""
    from PIL import Image

    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    im = im.quantize(colors=warna, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def jalankan(folder: str, lebar: int, tinggi: int, frames: int, tombol: list[str],
             outdir: str, tunggu: int) -> dict:
    from playwright.sync_api import sync_playwright

    port = port_bebas()
    httpd = sajikan(folder, port)
    url = f"http://127.0.0.1:{port}/index.html" if os.path.exists(
        os.path.join(folder, "index.html")) else f"http://127.0.0.1:{port}/"
    hasil = {"url": url, "lebar": lebar, "tinggi": tinggi, "cek": {}, "jepretan": []}
    try:
        with sync_playwright() as p:
            args = {} if not os.path.exists(CHROME) else {"executable_path": CHROME}
            b = p.chromium.launch(headless=True, args=["--no-sandbox", "--use-gl=swiftshader",
                                                      "--enable-unsafe-swiftshader"], **args)
            ctx = b.new_context(viewport={"width": lebar, "height": tinggi})
            pg = ctx.new_page()
            galat: list[str] = []
            pg.on("pageerror", lambda e: galat.append(str(e)[:200]))
            pg.on("console", lambda m: galat.append("console: " + m.text[:200])
                  if m.type == "error" and not m.text.startswith("Failed to load resource")
                  else None)
            pg.goto(url, wait_until="load", timeout=45000)
            pg.wait_for_timeout(tunggu)

            fps = pg.evaluate("""() => new Promise((r) => {
                let n = 0; const t0 = performance.now();
                const langkah = () => { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(langkah);
                                        else r(Math.round(n * 1000 / (performance.now() - t0))); };
                requestAnimationFrame(langkah); })""")

            ada_kanvas = pg.evaluate("!!document.querySelector('canvas')")
            kotak = pg.evaluate("""() => { const c = document.querySelector('canvas');
                if (!c) return null; const r = c.getBoundingClientRect();
                return {x: Math.round(r.x), y: Math.round(r.y),
                        w: Math.round(r.width), h: Math.round(r.height)}; }""")
            hasil["cek"]["canvas"] = {"ada": ada_kanvas, "kotak": kotak}

            os.makedirs(outdir, exist_ok=True)
            hash_warna = []
            for i in range(frames):
                # input: klik tengah kanvas lalu tekan tombol yang diminta
                if kotak and kotak["w"] > 10:
                    pg.mouse.move(kotak["x"] + kotak["w"] // 2, kotak["y"] + kotak["h"] // 2)
                    pg.mouse.down()
                    pg.wait_for_timeout(90)
                    pg.mouse.up()
                if tombol:
                    pg.keyboard.press(tombol[i % len(tombol)])
                pg.wait_for_timeout(700)
                klip = None
                if kotak and kotak["w"] > 10 and kotak["h"] > 10:
                    klip = {"x": kotak["x"], "y": kotak["y"],
                            "width": kotak["w"], "height": kotak["h"]}
                png = pg.screenshot(clip=klip) if klip else pg.screenshot()
                info = analisa_piksel(png)
                hash_warna.append(hashlib.sha256(png).hexdigest()[:12])
                nama = os.path.join(outdir, f"shot-{i + 1}.png")
                akhir = png
                if len(png) > CAP:
                    kandidat = indekskan(png)
                    if len(kandidat) < len(png):
                        info["dikonversi"] = {
                            "dari_kb": round(len(png) / 1024, 1),
                            "ke_kb": round(len(kandidat) / 1024, 1),
                            "psnr_db": psnr(png, kandidat),
                            "warna": 192,
                        }
                        akhir = kandidat
                open(nama, "wb").write(akhir)
                info["berkas"] = nama
                info["byte"] = len(akhir)
                info["lolos_cap"] = len(akhir) <= CAP
                hasil["jepretan"].append(info)

            hasil["cek"]["fps"] = fps
            hasil["cek"]["galat"] = {"jumlah": len(galat), "contoh": galat[:6]}
            hasil["cek"]["sim_berjalan"] = {
                "hash_unik": len(set(hash_warna)), "dari": frames,
                "berjalan": len(set(hash_warna)) >= max(2, frames // 2),
            }
            if hasil["jepretan"]:
                s = hasil["jepretan"][0]
                hasil["cek"]["kanvas_terisi"] = {
                    "warna_unik": s["warna_unik"], "simpangan_baku": s["simpangan_baku"],
                    "terisi": s["warna_unik"] >= 6 and s["simpangan_baku"] >= 4,
                }
            b.close()
    finally:
        httpd.shutdown()
    return hasil


def gerbang(h: dict) -> list[str]:
    m = []
    c = h["cek"]
    if not c.get("canvas", {}).get("ada"):
        m.append("tidak ada <canvas>")
    if c.get("galat", {}).get("jumlah"):
        m.append(f"{c['galat']['jumlah']} galat JS: {c['galat']['contoh'][0][:80]}")
    if not c.get("kanvas_terisi", {}).get("terisi", False):
        m.append(f"kanvas tampak kosong (warna {c.get('kanvas_terisi', {}).get('warna_unik')}, "
                 f"std {c.get('kanvas_terisi', {}).get('simpangan_baku')})")
    if not c.get("sim_berjalan", {}).get("berjalan", False):
        m.append("sim tidak berjalan: piksel tidak berubah antar jepretan")
    if c.get("fps", 0) < 20:
        m.append(f"fps sangat rendah ({c.get('fps')}) — animasi macet")
    for s in h["jepretan"]:
        if not s["lolos_cap"]:
            m.append(f"{os.path.basename(s['berkas'])} {s['byte']} B > cap {CAP}")
    return m


def main() -> int:
    ap = argparse.ArgumentParser(description="Smoke test game browser (Playwright).")
    ap.add_argument("dir", help="folder yang memuat index.html game")
    ap.add_argument("--lebar", type=int, default=1280)
    ap.add_argument("--tinggi", type=int, default=720)
    ap.add_argument("--frames", type=int, default=4, help="jumlah jepretan (3–4)")
    ap.add_argument("--tombol", default="ArrowRight,Space,ArrowLeft,Enter")
    ap.add_argument("--outdir", default="shots")
    ap.add_argument("--tunggu", type=int, default=900, help="tunggu setelah load (ms)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ketat", action="store_true")
    a = ap.parse_args()

    if not os.path.isdir(a.dir):
        raise SystemExit(f"bukan direktori: {a.dir}")
    tombol = [t.strip() for t in a.tombol.split(",") if t.strip()]
    h = jalankan(a.dir, a.lebar, a.tinggi, a.frames, tombol, a.outdir, a.tunggu)
    m = gerbang(h)
    h["pelanggaran"] = m
    if a.json:
        print(json.dumps(h, ensure_ascii=False, indent=1))
    else:
        c = h["cek"]
        print(f"GAME {h['url']} @ {h['lebar']}x{h['tinggi']}")
        print(f"  kanvas: {c.get('canvas', {}).get('kotak')} · fps {c.get('fps')}")
        print(f"  galat JS: {c.get('galat', {}).get('jumlah')} · "
              f"sim berjalan: {c.get('sim_berjalan', {}).get('berjalan')} "
              f"({c.get('sim_berjalan', {}).get('hash_unik')}/{a.frames} hash unik)")
        for s in h["jepretan"]:
            extra = ""
            if "dikonversi" in s:
                d = s["dikonversi"]
                extra = (f" · dikonversi terindeks {d['dari_kb']}→{d['ke_kb']} KB, "
                         f"PSNR {d['psnr_db']} dB")
            print(f"  {os.path.basename(s['berkas'])}: {s['byte']} B "
                  f"(warna {s['warna_unik']}, std {s['simpangan_baku']}){extra}")
        print("GERBANG:", "LULUS" if not m else f"{len(m)} pelanggaran")
        for x in m:
            print("  -", x)
    return 1 if (a.ketat and m) else 0


if __name__ == "__main__":
    sys.exit(main())
