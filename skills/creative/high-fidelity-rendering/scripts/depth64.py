#!/usr/bin/env python3
"""64-bit per pixel: RGBA 16-bit per kanal (PNG colour type 6, bit depth 16).

Klarifikasi istilah supaya tidak salah klaim:
  - "8-bit"  PNG  = 8 bit per kanal (32 bit/piksel untuk RGBA)
  - "16-bit" PNG  = 16 bit per kanal (64 bit/piksel untuk RGBA)  ← ini yang disebut "64-bit"
  - "64-bit" warna pada praktik gambar = 4 kanal × 16 bit = 64 bit per piksel

Modul ini: render linear float → tone map → kuantisasi 16-bit dengan dithering TPDF →
tulis PNG RGBA64. Juga bisa menurunkan ke 8-bit untuk juri (dengan dithering 8-bit) dan
mengukur berapa gradasi yang hilang pada masing-masing kedalaman.
"""
from __future__ import annotations
import os, struct, zlib
import numpy as np


def _chunk(tag: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def tulis_rgba64(arr: np.ndarray, path: str) -> int:
    """arr uint16 HxWx4 → PNG bit depth 16, colour type 6."""
    h, w, c = arr.shape
    assert c == 4, "RGBA64 butuh 4 kanal"
    raw = b"".join(b"\x00" + arr[y].astype(">u2").tobytes() for y in range(h))
    data = (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 16, 6, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(raw, 9))
            + _chunk(b"IEND", b""))
    open(path, "wb").write(data)
    return len(data)


def tulis_rgba8(arr8: np.ndarray, path: str) -> int:
    """arr8 uint8 HxWx4 → PNG bit depth 8, colour type 6."""
    from PIL import Image
    Image.fromarray(arr8, "RGBA").save(path, optimize=True)
    return os.path.getsize(path)


def tone_map(lin: np.ndarray, mode: str = "reinhard", exposure: float = 1.0) -> np.ndarray:
    """linear HDR (0..>1) → display 0..1. Reinhard sederhana / ACES-lite."""
    x = np.clip(lin * exposure, 0, None)
    if mode == "reinhard":
        y = x / (1.0 + x)
    elif mode == "aces":
        a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
        y = np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
    else:
        y = np.clip(x, 0, 1)
    return y


def srgb_encode(y: np.ndarray) -> np.ndarray:
    """Linear → sRGB (transfer function), supaya gradien tidak terlihat gelap di tengah."""
    return np.where(y <= 0.0031308, y * 12.92, 1.055 * np.power(np.clip(y, 0, 1), 1 / 2.4) - 0.055)


def kuantisasi(v: np.ndarray, bits: int, dither: bool = True, seed: int = 7) -> np.ndarray:
    """Kuantisasi 0..1 → integer bits, dengan dithering TPDF (triangular) supaya tidak banding."""
    levels = (1 << bits) - 1
    x = v * levels
    if dither:
        rng = np.random.default_rng(seed)
        # TPDF = beda dua uniform → noise segitiga, ±1 LSB
        x = x + (rng.random(x.shape) - rng.random(x.shape))
    return np.clip(np.rint(x), 0, levels).astype(np.uint16 if bits > 8 else np.uint8)


def hitung_band(kolom: np.ndarray) -> int:
    """Berapa langkah warna berbeda pada satu kolom gradien (bukti banding)."""
    return int(len(np.unique(kolom)))


def selisih_psnr(a: np.ndarray, b: np.ndarray, maxval: float) -> float:
    mse = float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))
    if mse == 0:
        return float("inf")
    return 20 * np.log10(maxval) - 10 * np.log10(mse)


def main(outdir: str = "/tmp/depth64"):
    os.makedirs(outdir, exist_ok=True)
    H, W = 512, 512
    # ---- "render" HDR: gradien langit + sumber cahaya 8x lebih terang dari putih
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    horizon = 1.0 - yy
    sky = np.stack([0.10 + 0.55 * horizon, 0.05 + 0.25 * horizon, 0.35 - 0.15 * horizon], -1)
    glow = np.exp(-(((xx - 0.72) ** 2 + (yy - 0.35) ** 2) / 0.02))[..., None] * np.array([6.5, 3.4, 1.2])
    lin = np.clip(sky + glow, 0, None)                        # >1 = HDR asli
    disp = srgb_encode(tone_map(lin, "aces", exposure=1.0))

    rgba = np.concatenate([disp, np.ones((H, W, 1))], -1)

    q16 = np.stack([kuantisasi(rgba[..., i], 16, True) for i in range(4)], -1)
    q8 = np.stack([kuantisasi(rgba[..., i], 8, True) for i in range(4)], -1)

    # versi 8-bit TANPA dither (yang biasa dipakai orang)
    q8n = np.stack([kuantisasi(rgba[..., i], 8, False) for i in range(4)], -1)

    p16 = os.path.join(outdir, "rgba64.png")
    p8 = os.path.join(outdir, "rgba32.png")
    p8n = os.path.join(outdir, "rgba32-nodither.png")
    b16 = tulis_rgba64(q16, p16)
    b8 = tulis_rgba8(q8, p8)
    b8n = tulis_rgba8(q8n, p8n)

    kol = slice(0, H)
    band16 = hitung_band(q16[:, W // 3, 0])
    band8 = hitung_band(q8[:, W // 3, 0])
    band8n = hitung_band(q8n[:, W // 3, 0])

    print(f"render HDR      : max linear {lin.max():.2f} (di atas 1.0 = butuh tone mapping)")
    print(f"RGBA64 (16/kanal): {b16:7} B · langkah warna di kolom gradien: {band16}")
    print(f"RGBA32 (8/kanal) : {b8:7} B · langkah warna (dither): {band8}")
    print(f"RGBA32 nodither  : {b8n:7} B · langkah warna: {band8n}")
    print(f"PSNR 16 vs 8     : {selisih_psnr(q16[..., :3] >> 8, q8[..., :3], 255):.2f} dB")
    print(f"berkas           : {p16} · {p8} · {p8n}")


if __name__ == "__main__":
    main()
