#!/usr/bin/env python3
"""vectorize.py — raster (PNG/JPG) -> true SVG dengan metrik yang dihitung.

Pakai vtracer (pip install vtracer). Untuk ilustrasi flat/palet terbatas pakai
--colors (8-16). Untuk foto/gradien jangan pakai vtracer -- gunakan potrace biner.

    python3 vectorize.py in.png out.svg                 # default: warna penuh
    python3 vectorize.py in.png out.svg --colors 8      # flat illustration -> 8 warna
    python3 vectorize.py in.png out.svg --colors 16 --speckle 8
    python3 vectorize.py in.png out.svg --binary        # potrace-style 1 warna (line art)

Cetak: ukuran sebelum/sesudah, rasio %, jumlah path, warna hex unik, waktu detik.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time

from PIL import Image


def png_stats(path: str):
    im = Image.open(path).convert("RGB")
    return im.size, len(im.getcolors(maxcolors=1 << 24) or [])


def svg_metrics(text: str):
    paths = text.count("<path")
    hexes = set(re.findall(r'fill="(#[0-9a-fA-F]{3,8})"', text))
    return paths, len(hexes)


def vectorize(src: str, dst: str, colors: int | None, mode: str,
              hierarchical: str, speckle: int, binary: bool) -> dict:
    import vtracer

    size0 = os.path.getsize(src)
    dims, ncolors = png_stats(src)
    t0 = time.time()

    if binary:
        # biner: 1 warna, cepat, untuk line art / siluet.
        cfg = vtracer.Config()
        try:
            cfg.mode = "polygon"
        except Exception:
            pass
        try:
            cfg.hierarchical = "cutout"
        except Exception:
            pass
        try:
            cfg.max_colors = 2
        except Exception:
            pass
        try:
            cfg.filter_speckle = speckle
        except Exception:
            pass
        cfg.convert_file(src, dst)
    elif colors:
        cfg = vtracer.Config()
        for k, v in (("mode", mode), ("hierarchical", hierarchical),
                     ("max_colors", colors), ("filter_speckle", speckle)):
            try:
                setattr(cfg, k, v)
            except Exception:
                pass
        cfg.convert_file(src, dst)
    else:
        vtracer.convert_file(src, dst)

    dt = time.time() - t0
    size1 = os.path.getsize(dst)
    paths, hexes = svg_metrics(open(dst, encoding="utf-8", errors="replace").read())
    rep = {
        "src": src, "dst": dst,
        "dims": dims, "src_colors": ncolors,
        "src_bytes": size0, "dst_bytes": size1,
        "ratio_pct": round(size1 / size0 * 100, 1),
        "paths": paths, "svg_colors": hexes, "seconds": round(dt, 3),
    }
    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description="Vektorisasi raster -> SVG + metrik")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--colors", type=int, default=None,
                    help="batasi palet (8-16 untuk ilustrasi flat); kosong = warna penuh")
    ap.add_argument("--mode", default="polygon", choices=["polygon", "spline", "none"])
    ap.add_argument("--hierarchical", default="cutout", choices=["cutout", "stacked"])
    ap.add_argument("--speckle", type=int, default=4, help="buang bintik < n px")
    ap.add_argument("--binary", action="store_true", help="1 warna (line art/siluet)")
    a = ap.parse_args()

    r = vectorize(a.src, a.dst, a.colors, a.mode, a.hierarchical, a.speckle, a.binary)
    print(f"SUMBER   {r['dims'][0]}x{r['dims'][1]}  {r['src_bytes']/1024:.1f} KiB  warna={r['src_colors']}")
    print(f"SVG      {r['dst_bytes']/1024:.1f} KiB  ({r['ratio_pct']}% dari sumber)  "
          f"path={r['paths']}  warna_svg={r['svg_colors']}")
    print(f"WAKTU    {r['seconds']}s  ->  {r['dst']}")
    if r["ratio_pct"] > 100:
        print("CATATAN  SVG lebih besar dari PNG: sumber bergradien/foto. "
              "Pakai --colors 8..16 atau --binary, atau jangan vektorkan foto.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
