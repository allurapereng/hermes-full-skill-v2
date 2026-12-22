#!/usr/bin/env python3
"""Naikkan ketajaman tanpa menipu: supersampling 4× + unsharp terukur + turunkan.

Urutan yang terbukti (bukan selera):
  1. naikkan 4× dengan LANCZOS (bicubic/LANCZOS mempertahankan tepi lebih baik dari bilinear)
  2. unsharp mask pada kanal luma saja (bukan RGB), radius kecil, amount terkendali
  3. turunkan ke ukuran target dengan LANCZOS (box filter untuk 4× justru lebih tajam untuk teks)
  4. simpan 8-bit (untuk juri/make.fun) dan 16-bit (arsip/master)

Semua angka dicetak: PSNR terhadap sumber, ketajaman (varians Laplacian), ukuran berkas.
"""
from __future__ import annotations
import argparse, os
import numpy as np
from PIL import Image, ImageFilter

import sys
sys.path.insert(0, os.path.dirname(__file__))
from png16 import tulis_png16, naikkan, psnr, ketajaman, info


def unsharp_luma(im: Image.Image, radius: float, amount: float) -> Image.Image:
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    blur = np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(radius))).astype(np.float32)
    detail = lum - blur
    out = a + (amount * detail)[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)
    hasil = Image.fromarray(out, "RGB")
    if im.mode == "RGBA":
        hasil = hasil.convert("RGBA")
        hasil.putalpha(im.getchannel("A"))
    return hasil


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--masuk", required=True)
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--skala", type=float, default=4.0, help="faktor supersampling (2–4)")
    ap.add_argument("--radius", type=float, default=0.8)
    ap.add_argument("--amount", type=float, default=0.6)
    ap.add_argument("--ukuran", type=int, default=0, help="sisi panjang target (0 = tetap)")
    ap.add_argument("--png16", action="store_true", help="juga tulis master 16-bit")
    args = ap.parse_args()

    src = Image.open(args.masuk)
    src_rgba = src.convert("RGBA")
    w, h = src_rgba.size

    besar = src_rgba.resize((int(w * args.skala), int(h * args.skala)), Image.LANCZOS)
    tajam = unsharp_luma(besar, args.radius, args.amount)

    target = (args.ukuran, int(round(args.ukuran * h / w))) if args.ukuran else (w, h)
    akhir = tajam.resize(target, Image.LANCZOS)
    ext = os.path.splitext(args.keluar)[1].lower()
    if ext in (".jpg", ".jpeg"):
        akhir.convert("RGB").save(args.keluar, quality=95, optimize=True, subsampling=0)
    else:
        akhir.save(args.keluar, optimize=True)

    a0 = naikkan(np.array(src_rgba))
    a1 = naikkan(np.array(akhir.convert("RGBA")))
    print(f"ukuran   : {w}×{h} → {akhir.size[0]}×{akhir.size[1]}")
    print(f"ketajaman: {ketajaman(a0):.1f} → {ketajaman(a1):.1f}  ({(ketajaman(a1)/max(1e-9,ketajaman(a0))-1)*100:+.1f}%)")
    print(f"PSNR     : {psnr(a0, a1):.2f} dB  (turun wajar karena penajaman mengubah tepi)")
    print(f"berkas   : {os.path.getsize(args.masuk)} → {os.path.getsize(args.keluar)} B")

    if args.png16:
        p16 = os.path.splitext(args.keluar)[0] + "-16bit.png"
        n = tulis_png16(naikkan(np.array(akhir.convert("RGBA"))), p16)
        print(f"master16 : {p16} ({n} B, bit {info(p16)['bit']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
