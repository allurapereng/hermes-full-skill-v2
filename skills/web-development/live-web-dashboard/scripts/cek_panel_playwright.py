#!/usr/bin/env python3
"""Verifikator interaksi panel lokal — Chrome sistem + playwright.

KENAPA ADA: panel di VPS ini sering hanya bisa dibuka dari loopback atau lewat proksi
`/<nama>/` di panel induk 8080, dan harness browser eksternal menolak alamat privat.
Skrip ini membuktikan INTERAKSI (kolom terisi, tombol bekerja, hasil muncul, galat JS,
overflow), bukan hanya "HTTP 200".

CONTOH
  python3 cek_panel_playwright.py \
      --url http://127.0.0.1:8080/aws/ \
      --isi '#masuk=@/tmp/teks_uji.txt' \
      --klik 'RAPIKAN' --tunggu '.blok' \
      --hitung '.blok,.blok pre' \
      --baca '#hasil .catatan' \
      --viewport 1280,390

HIGIENE: jangan menaruh nilai rahasia sebagai argumen (muncul di `ps`) — tulis ke berkas,
pakai `@berkas`, lalu hapus berkasnya sesudah uji.
"""
from __future__ import annotations

import argparse
import sys


def baca_nilai(v: str) -> str:
    if v.startswith("@"):
        with open(v[1:], "r", errors="replace") as f:
            return f.read()
    return v


def uji(pw, a, lebar: int, tinggi: int) -> list[str]:
    p = pw.chromium.launch(channel="chrome", args=["--no-sandbox"])
    hal = p.new_page(viewport={"width": lebar, "height": tinggi})
    galat: list[str] = []
    hal.on("pageerror", lambda e: galat.append("pageerror: " + str(e)))
    hal.on("console", lambda m: galat.append("console: " + m.text) if m.type == "error" else None)
    keluar: list[str] = [f"== viewport {lebar}x{tinggi} =="]

    hal.goto(a.url, wait_until="domcontentloaded")
    hal.wait_for_timeout(a.diam_ms)
    for isi in a.isi or []:
        sel, _, nilai = isi.partition("=")
        hal.fill(sel.strip(), baca_nilai(nilai))
    for teks in a.klik or []:
        hal.evaluate(
            "(t)=>[...document.querySelectorAll('button,a,label')]"
            ".find(e=>e.innerText.trim()===t)?.click()", teks.strip())
    for sel in a.klik_sel or []:
        hal.click(sel.strip())
    if a.tunggu:
        try:
            hal.wait_for_selector(a.tunggu, timeout=a.timeout_ms)
        except Exception as e:
            keluar.append(f"  TUNGGU GAGAL {a.tunggu}: {type(e).__name__}")
    hal.wait_for_timeout(a.diam2_ms)

    for sel in (a.hitung or "").split(","):
        if sel.strip():
            n = hal.eval_on_selector_all(sel.strip(), "e=>e.length")
            keluar.append(f"  hitung {sel.strip():<28} = {n}")
    for sel in a.baca or []:
        el = hal.query_selector(sel)
        teks = (el.inner_text() if el else "<tidak ada>").replace("\n", " | ")
        keluar.append(f"  baca {sel}: {teks[:300]}")
    keluar.append(f"  overflow-x = {hal.evaluate('document.body.scrollWidth - window.innerWidth')} px")
    keluar.append(f"  galat JS  = {galat[:4] if galat else 'bersih'}")
    p.close()
    return keluar


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--isi", action="append", help="selector=nilai (nilai boleh @berkas)")
    ap.add_argument("--klik", action="append", help="teks tombol, dicocokkan PERSIS via innerText")
    ap.add_argument("--klik-sel", action="append", help="klik lewat selector CSS")
    ap.add_argument("--tunggu", help="selector elemen hasil yang harus muncul")
    ap.add_argument("--hitung", help="daftar selector dipisah koma -> cetak jumlah elemen")
    ap.add_argument("--baca", action="append", help="selector yang isinya dicetak")
    ap.add_argument("--viewport", default="1280,390", help="daftar lebar viewport dipisah koma")
    ap.add_argument("--timeout-ms", dest="timeout_ms", type=int, default=20000)
    ap.add_argument("--diam-ms", dest="diam_ms", type=int, default=1200)
    ap.add_argument("--diam2-ms", dest="diam2_ms", type=int, default=2500)
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("playwright belum ada: python3 -m pip install playwright", file=sys.stderr)
        return 2

    baris: list[str] = []
    with sync_playwright() as pw:
        for lebar in a.viewport.split(","):
            baris += uji(pw, a, int(lebar.strip()), 900)
    print("\n".join(baris))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
