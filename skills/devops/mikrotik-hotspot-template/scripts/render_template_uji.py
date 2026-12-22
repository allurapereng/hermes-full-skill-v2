#!/usr/bin/env python3
"""Render template hotspot MikroTik memakai nilai contoh ke folder `_uji`.

Gunanya: memeriksa tampilan di browser biasa tanpa router. Penanda $(if)…$(else)…$(endif)
(boleh bertumpuk, boleh ada $(elif)) dipilih sesuai nilai contoh, lalu sisa $(nama) diganti
nilai contoh juga.

JANGAN pakai regex non-greedy untuk blok bertumpuk — pola `$(if)…$(else)…$(endif)` yang
bertumpuk saling cocok dan bisa menghapus SELURUH isi berkas (pernah menghasilkan 0 byte).
Skrip ini memakai pemindai tumpukan.

Pakai:
    python3 render_template_uji.py <folder_template> [folder_uji]
"""
from __future__ import annotations

import os
import re
import shutil
import sys

# nilai contoh per variabel MikroTik; tambahkan sesuai kebutuhan template
ISI = {
    "username": "ABC12345", "error": "", "mac": "AA:BB:CC:DD:EE:FF", "ip": "10.5.50.50",
    "link-login-only": "", "link-orig": "", "link-orig-esc": "", "link-login": "login.html",
    "link-logout": "login.html", "link-status": "status.html", "link-redirect": "status.html",
    "link-advert": "radvert.html", "chap-id": "c0", "chap-challenge": "deadbeef",
    "session-time-left": "1h 20m", "uptime": "0d1h20m30s", "bytes-in-nice": "12.5 MiB",
    "bytes-out-nice": "88.1 MiB", "refresh-timeout": "300", "refresh-timeout-secs": "300",
    "remain-bytes-out": "0", "hostname": "HOTSPOT", "location-id": "1",
    "location-name": "Hotspot", "popup": "false", "error-orig": "", "trial": "yes",
    "logged-in": "no", "login-by-mac": "no", "http-status": "", "http-header": "",
    "advert-pending": "no", "blocked": "no",
}
TOKEN = re.compile(r'\$\((if\s+[^)]+|[a-z0-9-]+)\)')


def _nilai(syarat: str) -> bool:
    """Evaluasi syarat sederhana: 'x', '!x', "x == 'y'", 'x != y'."""
    s = syarat.strip()
    m = re.match(r'([a-z0-9-]+)\s*(==|!=)\s*["\']?([^"\']*)["\']?$', s)
    if m:
        kiri, op, kanan = m.group(1), m.group(2), m.group(3)
        sama = str(ISI.get(kiri, "")) == kanan
        return sama if op == "==" else not sama
    negasi = s.startswith("!")
    kunci = s.lstrip("!").strip()
    ada = str(ISI.get(kunci, "yes")) not in ("", "no", "false")
    return (not ada) if negasi else ada


def _cari_penutup(t: str, mulai: int) -> tuple[int, int]:
    """Kembalikan (posisi else teratas, posisi endif) untuk blok yang mulai di `mulai`."""
    kedalaman, else_pos, i = 1, -1, mulai
    while i < len(t):
        m = TOKEN.search(t, i)
        if not m:
            break
        isi = m.group(1)
        if isi.startswith("if "):
            kedalaman += 1
        elif isi == "endif":
            kedalaman -= 1
            if kedalaman == 0:
                return else_pos, m.start()
        elif isi in ("else",) and kedalaman == 1:
            else_pos = m.start()
        elif isi.startswith("elif ") and kedalaman == 1 and else_pos < 0:
            else_pos = m.start()   # diperlakukan sebagai cabang alternatif
        i = m.end()
    return else_pos, len(t)


def render(t: str) -> str:
    hasil, i = [], 0
    while i < len(t):
        m = TOKEN.search(t, i)
        if not m:
            hasil.append(t[i:])
            break
        hasil.append(t[i:m.start()])
        isi = m.group(1)
        if isi.startswith("if "):
            else_pos, endif = _cari_penutup(t, m.end())
            if _nilai(isi[3:]):
                hasil.append(render(t[m.end():else_pos if else_pos >= 0 else endif]))
            elif else_pos >= 0:
                lanjut = t.index(")", else_pos) + 1
                if t[else_pos:lanjut].startswith("$(elif"):          # elif -> evaluasi lagi
                    hasil.append(render(t[else_pos:endif] + "$(endif)"))
                else:
                    hasil.append(render(t[lanjut:endif]))
            i = endif + len("$(endif)")
        else:
            hasil.append(ISI.get(isi, "contoh"))
            i = m.end()
    return "".join(hasil)


def main() -> None:
    akar = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    uji = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(akar, "_uji"))
    if os.path.isdir(uji):
        shutil.rmtree(uji)
    shutil.copytree(akar, uji, ignore=shutil.ignore_patterns("_asli", "_uji"))
    for f in sorted(os.listdir(uji)):
        if not f.endswith(".html"):
            continue
        p = os.path.join(uji, f)
        teks = render(open(p, encoding="utf-8", errors="replace").read())
        open(p, "w", encoding="utf-8").write(teks)
        if len(teks.strip()) < 40:
            print(f"  PERINGATAN {f}: hasil hanya {len(teks)} byte — periksa parser/penanda")
    print(f"folder uji: {uji}")
    print("sesudah regenerasi folder ini, MATIKAN dan START ULANG server http-nya "
          "(proses memegang inode lama -> halaman kosong).")


if __name__ == "__main__":
    main()
