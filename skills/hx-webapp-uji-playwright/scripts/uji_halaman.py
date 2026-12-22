#!/usr/bin/env python3
"""uji_halaman.py — buktikan satu halaman web lokal benar-benar bekerja.

Yang diukur: status HTTP, teks yang diharapkan, jumlah elemen selektor, pesan
konsol, error JS, request gagal, dan tangkapan layar. Keluar 0 hanya bila semua
harapan terpenuhi.

Pakai:
  python3 uji_halaman.py --url http://127.0.0.1:8861/ --tunggu "#daftar li" \
      --harap-teks "siap" --selektor "#daftar li" --min 3 --outdir bukti
Kontrol negatif: ganti --harap-teks dengan teks yang tidak ada -> exit 1.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME = "/usr/bin/google-chrome"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--tunggu", default=None, help="selektor yang harus muncul")
    ap.add_argument("--harap-teks", default=None)
    ap.add_argument("--selektor", default=None, help="selektor yang dihitung")
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--outdir", default="bukti")
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    cap, konsol, galat, gagal = [], [], [], []
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
        pg = br.new_page()
        pg.on("console", lambda m: konsol.append(f"{m.type}:{m.text}"))
        pg.on("pageerror", lambda e: galat.append(str(e)))
        pg.on("requestfailed", lambda r: gagal.append(f"{r.url} {r.failure}"))
        resp = pg.goto(a.url, wait_until="networkidle", timeout=20000)
        if a.tunggu:
            pg.wait_for_selector(a.tunggu, timeout=10000)
        teks = pg.inner_text("body")
        jumlah = pg.locator(a.selektor).count() if a.selektor else None
        pg.screenshot(path=str(out / "layar.png"), full_page=True)
        (out / "konsol.txt").write_text("\n".join(konsol) or "(kosong)")
        hasil = {
            "waktu": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "url": a.url,
            "status": resp.status if resp else None,
            "judul": pg.title(),
            "selektor": a.selektor,
            "jumlah": jumlah,
            "konsol": konsol,
            "error_js": galat,
            "request_gagal": gagal,
            "layar": str(out / "layar.png"),
        }
        (out / "hasil.json").write_text(json.dumps(hasil, indent=1))
        print(json.dumps(hasil, indent=1))
        br.close()
    salah = []
    if not resp or resp.status >= 400:
        salah.append(f"status {resp.status if resp else 'tanpa respons'}")
    if a.harap_teks and a.harap_teks not in teks:
        salah.append(f"teks '{a.harap_teks}' tidak ada")
    if jumlah is not None and jumlah < a.min:
        salah.append(f"selektor {a.selektor} hanya {jumlah} < {a.min}")
    if galat:
        salah.append(f"{len(galat)} error JS")
    if salah:
        print("GAGAL: " + "; ".join(salah))
        return 1
    print("LULUS: semua harapan terpenuhi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
