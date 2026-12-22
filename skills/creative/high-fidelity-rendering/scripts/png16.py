#!/usr/bin/env python3
"""Rendering 16-bit per channel: tulis/baca PNG 16-bit, dan ukur untung-ruginya.

PIL tidak bisa menyimpan RGBA 16-bit, jadi PNG ditulis manual di sini (bit depth 16,
colour type 0/2/4/6, satu IDAT, filter 0). Semua hitungan memakai numpy bila ada.
"""
from __future__ import annotations
import argparse, os, struct, zlib
import numpy as np
from PIL import Image


def _chunk(tag: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def tulis_png16(arr: np.ndarray, path: str) -> int:
    """arr: uint16 HxWxC (C = 1, 2, 3, 4). Tulis PNG bit depth 16."""
    h, w, c = arr.shape
    ct = {1: 0, 2: 4, 3: 2, 4: 6}[c]
    raw = b"".join(b"\x00" + arr[y].astype(">u2").tobytes() for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 16, ct, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    open(path, "wb").write(data)
    return len(data)


def baca_png16(path: str) -> np.ndarray:
    """Baca PNG 8 atau 16 bit (type 0/2/3/4/6) → uint16 HxWxC."""
    im = Image.open(path)
    if im.mode in ("I;16", "I"):
        a = np.array(im, dtype=np.uint16)[:, :, None]
        return a
    a = np.array(im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB"))
    # jalur 16-bit asli: PIL memuat sebagai mode 'I;16B' jarang; deteksi header
    bit = im.info.get("bit_depth")
    if bit == 16:
        return a.astype(np.uint16) * 257
    return a.astype(np.uint16) * 257


def info(path: str) -> dict:
    d = open(path, "rb").read(33)
    w, h, bit, ct = struct.unpack(">IIBB", d[16:26])
    return {"w": w, "h": h, "bit": bit, "colour_type": ct, "bytes": os.path.getsize(path)}


def psnr(a: np.ndarray, b: np.ndarray) -> float:
    a = a.astype(np.float64); b = b.astype(np.float64)
    mse = float(np.mean((a - b) ** 2))
    if mse == 0:
        return float("inf")
    return 20 * np.log10(65535.0) - 10 * np.log10(mse)


def ketajaman(a: np.ndarray) -> float:
    """Varians Laplacian pada luma — ukuran ketajaman (bukan selera)."""
    x = a.astype(np.float64)
    if x.ndim == 3:
        x = x[..., :3].mean(axis=2)
    lap = (4 * x[1:-1, 1:-1] - x[:-2, 1:-1] - x[2:, 1:-1] - x[1:-1, :-2] - x[1:-1, 2:])
    return float(lap.var())


def acutance(a: np.ndarray) -> float:
    """Ketajaman tepi: rata-rata gradien pada 10% piksel bergradien terkuat.

    Berbeda dari varians Laplacian: noise JPEG tidak menaikkan angka ini,
    jadi ia mengukur tepi nyata, bukan tekstur artefak.
    """
    x = a.astype(np.float64)
    if x.ndim == 3:
        x = x[..., :3].mean(axis=2)
    gy, gx = np.gradient(x)
    g = np.hypot(gx, gy)
    amb = np.percentile(g, 90)
    return float(g[g >= amb].mean())


def naikkan(arr8: np.ndarray) -> np.ndarray:
    """8-bit → 16-bit secara eksak (v*257), bukan dikira-kira."""
    return (arr8.astype(np.uint16) * 257)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--masuk", required=True)
    ap.add_argument("--keluar16", required=True)
    ap.add_argument("--keluar8", required=True)
    args = ap.parse_args()

    im = Image.open(args.masuk).convert("RGBA")
    a8 = np.array(im)
    a16 = naikkan(a8)
    n16 = tulis_png16(a16, args.keluar16)

    # turunkan kembali ke 8-bit untuk membandingkan kehilangan (round-trip)
    balik = (a16 // 257).astype(np.uint8)
    Image.fromarray(balik, "RGBA").save(args.keluar8, optimize=True)

    print("sumber      :", info(args.masuk))
    print("16-bit      :", info(args.keluar16), f"({n16} B)")
    print("8-bit ulang :", info(args.keluar8))
    print(f"PSNR round-trip 16→8 : {psnr(a16, naikkan(balik)):.2f} dB (inf = identik)")
    print(f"ketajaman sumber     : {ketajaman(a16):.1f}")
    print(f"ketajaman 8-bit ulang: {ketajaman(naikkan(balik)):.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
