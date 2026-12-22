#!/usr/bin/env python3
"""Metrik karya visual sebelum dinilai vision: ukuran, palet, kontras, kepadatan tinta.

Pakai: python3 analisis_karya.py <gambar.png>
Keluaran: JSON + ringkasan yang bisa langsung dipakai mengisi rubrik 10 komponen.
"""
import json
import sys

from PIL import Image


def main() -> int:
    p = sys.argv[1]
    im = Image.open(p).convert("RGB")
    w, h = im.size
    kecil = im.resize((min(w, 800), int(min(w, 800) * h / w)))
    warna = kecil.getcolors(maxcolors=1 << 24) or []
    warna.sort(reverse=True)
    total = sum(c for c, _ in warna) or 1
    dominan = [{"rgb": list(rgb), "persen": round(c * 100 / total, 1)} for c, rgb in warna[:6]]
    abu = kecil.convert("L")
    hist = abu.histogram()
    gelap = sum(hist[:80]) * 100 / total
    terang = sum(hist[200:]) * 100 / total
    # kepadatan teks kasar: tepi tajam per piksel
    tepi = 0
    px = abu.load()
    for y in range(0, abu.size[1] - 1, 2):
        for x in range(0, abu.size[0] - 1, 2):
            if abs(px[x, y] - px[x + 1, y]) > 40 or abs(px[x, y] - px[x, y + 1]) > 40:
                tepi += 1
    kepadatan = round(tepi * 100 / (abu.size[0] * abu.size[1] / 4), 2)
    hasil = {
        "berkas": p, "ukuran": [w, h], "rasio": round(w / h, 3),
        "warna_dominan": dominan,
        "persen_gelap": round(gelap, 1), "persen_terang": round(terang, 1),
        "kepadatan_tepi_persen": kepadatan,
        "catatan": [
            "kepadatan_tepi > 8% biasanya berarti teks padat (bagus untuk frontpage, buruk untuk poster minimalis)",
            "warna dominan > 8 berarti palet berantakan",
            "persen_terang > 70 dan gelap > 10 = kontras aman untuk teks",
        ],
    }
    print(json.dumps(hasil, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
