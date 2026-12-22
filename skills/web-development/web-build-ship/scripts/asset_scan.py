#!/usr/bin/env python3
"""asset_scan.py — audit folder situs statis TANPA browser.

Yang diperiksa:
  · byte per berkas + total per jenis (html/css/js/img/font/lain)
  · berkas lebih besar dari cap (default 300 KB)
  · rujukan jaringan keluar (http://, https://) di HTML/CSS/JS — situs statis
    yang "tanpa jaringan" tidak boleh memanggil CDN/font eksternal
  · jejak lokal yang tidak boleh ikut rilis: localhost, 127.0.0.1, /root/, C:\\
  · HTML wajib punya <title>, <meta name="viewport">, lang=
  · aset yang dirujuk tapi tidak ada (href/src relatif)

Pemakaian:
  asset_scan.py /root/mikrotik-php/hosted
  asset_scan.py dist --cap-kb 200 --json --ketat
  asset_scan.py . --abaikan node_modules,.git

Keluar 0 bila bersih, 1 bila --ketat dan ada temuan.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

JENIS = {
    ".html": "html", ".htm": "html",
    ".css": "css",
    ".js": "js", ".mjs": "js",
    ".png": "img", ".jpg": "img", ".jpeg": "img", ".webp": "img", ".avif": "img",
    ".gif": "img", ".svg": "img", ".ico": "img",
    ".woff": "font", ".woff2": "font", ".ttf": "font", ".otf": "font",
}
RE_URL = re.compile(r"""(?:src|href)\s*=\s*["'](https?://[^"']+)["']|url\(\s*["']?(https?://[^)"']+)""", re.I)
RE_LOKAL = re.compile(r"(localhost|127\.0\.0\.1|0\.0\.0\.0|/root/|[A-Za-z]:\\\\)")
RE_RUJUK = re.compile(r"""(?:src|href)\s*=\s*["']([^"'#?]+)["']""", re.I)


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit byte & jejak folder situs statis.")
    ap.add_argument("dir")
    ap.add_argument("--cap-kb", type=int, default=300, help="cap per berkas (KB)")
    ap.add_argument("--abaikan", default="node_modules,.git,.venv,__pycache__")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ketat", action="store_true")
    a = ap.parse_args()

    lewati = {x.strip() for x in a.abaikan.split(",") if x.strip()}
    if not os.path.isdir(a.dir):
        raise SystemExit(f"bukan direktori: {a.dir}")

    total = {"html": 0, "css": 0, "js": 0, "img": 0, "font": 0, "lain": 0}
    besar, luar, jejak, html_masalah, rujukan_hilang, mutlak = [], [], [], [], [], []
    jumlah = 0
    cap = a.cap_kb * 1024

    for akar, dirs, files in os.walk(a.dir):
        dirs[:] = [d for d in dirs if d not in lewati]
        for nama in files:
            p = os.path.join(akar, nama)
            rel = os.path.relpath(p, a.dir)
            try:
                ukuran = os.path.getsize(p)
            except OSError:
                continue
            jumlah += 1
            ext = os.path.splitext(nama)[1].lower()
            jenis = JENIS.get(ext, "lain")
            total[jenis] += ukuran
            if ukuran > cap:
                besar.append({"berkas": rel, "kb": round(ukuran / 1024, 1)})
            if jenis in ("html", "css", "js"):
                try:
                    teks = open(p, encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                for m in RE_URL.finditer(teks):
                    url = (m.group(1) or m.group(2) or "").strip()
                    if url and not url.startswith("data:"):
                        luar.append({"berkas": rel, "url": url[:100]})
                for m in RE_LOKAL.finditer(teks):
                    jejak.append({"berkas": rel, "jejak": m.group(0)})
                if jenis == "html":
                    rendah = teks.lower()
                    if "<title" not in rendah:
                        html_masalah.append({"berkas": rel, "kurang": "title"})
                    if 'name="viewport"' not in rendah and "name='viewport'" not in rendah:
                        html_masalah.append({"berkas": rel, "kurang": "viewport"})
                    if "<html" in rendah and not re.search(r"<html[^>]*lang=", rendah):
                        html_masalah.append({"berkas": rel, "kurang": "lang"})
                    for m in RE_RUJUK.finditer(teks):
                        tuju = m.group(1).strip()
                        if tuju.startswith(("http", "//", "mailto:", "tel:", "javascript:", "data:")):
                            continue
                        if tuju.startswith("/"):
                            # mutlak terhadap doc root: di hosting sah, di subfolder patah
                            mutlak.append({"berkas": rel, "rujukan": tuju[:80]})
                            continue
                        kandidat = os.path.normpath(os.path.join(os.path.dirname(p), tuju.split("?")[0]))
                        if not os.path.exists(kandidat):
                            rujukan_hilang.append({"berkas": rel, "rujukan": tuju[:80]})

    hasil = {
        "dir": os.path.abspath(a.dir),
        "berkas": jumlah,
        "kb": {k: round(v / 1024, 1) for k, v in total.items()},
        "kb_total": round(sum(total.values()) / 1024, 1),
        "cap_kb": a.cap_kb,
        "berkas_besar": besar,
        "rujukan_luar": luar,
        "jejak_lokal": jejak,
        "html_masalah": html_masalah,
        "rujukan_hilang": rujukan_hilang,
        "rujukan_mutlak": mutlak,
    }
    temuan = sum(len(hasil[k]) for k in ("berkas_besar", "rujukan_luar", "jejak_lokal",
                                         "html_masalah", "rujukan_hilang"))
    hasil["jumlah_temuan"] = temuan

    if a.json:
        print(json.dumps(hasil, ensure_ascii=False, indent=1))
    else:
        kb = hasil["kb"]
        print(f"{hasil['dir']} · {jumlah} berkas · {hasil['kb_total']} KB "
              f"(html {kb['html']} · css {kb['css']} · js {kb['js']} · img {kb['img']} · "
              f"font {kb['font']} · lain {kb['lain']})")
        for k, label in (("berkas_besar", f"berkas > {a.cap_kb} KB"),
                         ("rujukan_luar", "rujukan keluar (CDN)"),
                         ("jejak_lokal", "jejak lokal"),
                         ("html_masalah", "HTML kurang"),
                         ("rujukan_hilang", "rujukan tidak ada"),
                         ("rujukan_mutlak", "rujukan mutlak (/...) — patah di subfolder")):
            if hasil[k]:
                print(f"  {label}: {len(hasil[k])}")
                for x in hasil[k][:8]:
                    print("    ", json.dumps(x, ensure_ascii=False))
        print("TEMUAN:", temuan)
    return 1 if (a.ketat and temuan) else 0


if __name__ == "__main__":
    sys.exit(main())
