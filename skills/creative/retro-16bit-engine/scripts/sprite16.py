#!/usr/bin/env python3
"""Sprite 24×32 prosedural: outline, 3 shade, rim light, 4 frame jalan + idle.

Kenapa prosedural: sprite 16×16 statis dinilai vision sebagai "blob". Dengan bentuk
eksplisit (kepala, badan, sayap, kaki) + outline 1 px + bayangan internal, siluet terbaca
di 32 px, dan 4 frame memberi animasi yang bisa dipakai engine.

Verifikasi tercetak: warna per sprite (≤16), blok integer seragam, tinggi siluet.
"""
from __future__ import annotations
import sys
import numpy as np
from PIL import Image

W, H = 24, 32
S = 6

INK = (12, 10, 20)
BODY = [(70, 46, 30), (124, 78, 46), (182, 128, 74)]      # gelap, mid, terang
SKIN = [(96, 60, 40), (152, 100, 58), (214, 160, 104)]
RED = [(150, 40, 40), (214, 80, 60), (246, 140, 96)]
GOLD = [(214, 150, 60), (255, 226, 150)]
WHITE = (240, 244, 250)
PAL = [INK] + BODY + SKIN + RED + GOLD + [WHITE]
IDX = {c: i + 1 for i, c in enumerate(PAL)}
EMPTY = 0


def ell(cx, cy, rx, ry):
    ys, xs = np.ogrid[:H, :W]
    return ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 <= 1.0


def mask_to(img, m, c):
    img[m] = IDX[c]


def shade(img, m, colors):
    """Isi mask dengan 3 shade: terang di kanan-atas, gelap di kiri-bawah."""
    ys, xs = np.where(m)
    if len(ys) == 0:
        return
    cx, cy = xs.mean(), ys.mean()
    for y, x in zip(ys, xs):
        t = ((x - cx) / (W * 0.5)) - ((y - cy) / (H * 0.6))   # -1..1
        img[y, x] = IDX[colors[2] if t > 0.22 else colors[0] if t < -0.22 else colors[1]]


def body_frame(frame: int) -> np.ndarray:
    """frame 0..3 = jalan; 4 = idle (dada tegak)."""
    img = np.zeros((H, W), dtype=np.uint8)
    lean = [0, 1, 0, -1][frame % 4] if frame < 4 else 0
    bob = [0, -1, 0, -1][frame % 4] if frame < 4 else 0

    # badan (elips besar) + ekor
    b = ell(12 + lean, 19 + bob, 8.2, 8.6)
    shade(img, b, BODY)
    tail = ell(4 + lean, 15 + bob, 3.6, 3.2)
    shade(img, tail, BODY)

    # kepala
    hd = ell(14 + lean, 8 + bob, 5.4, 5.0)
    shade(img, hd, SKIN)
    # paruh
    beak = ell(19 + lean, 9 + bob, 2.0, 1.4)
    mask_to(img, beak & ~hd, GOLD[0])
    # wattle (merah) di bawah paruh
    wl = ell(18 + lean, 12 + bob, 1.4, 1.8)
    mask_to(img, wl, RED[1])
    # mata
    img[7 + bob, 15 + lean] = IDX[WHITE]
    img[7 + bob, 16 + lean] = IDX[INK]

    # sayap (di sisi kiri, 2 shade)
    wg = ell(9 + lean, 18 + bob, 3.4, 5.0)
    shade(img, wg, BODY[::-1])

    # kaki: dua batang, bergantian menurut frame
    # kaki 3 segmen (paha → betis → cakar) supaya ada sendi; idle = pose frame 0
    poses = [(0, 1), (2, -1), (0, 1), (-1, 2)][frame % 4] if frame < 4 else (0, 1)
    for lx, step in ((-1, poses[0]), (4, poses[1])):
        base_x = 12 + lean + lx
        # paha (miring)
        for i in range(3):
            y = 25 + bob + i
            xx = base_x + (1 if step > 0 else -1) * (i // 2)
            if 0 <= xx < W: img[y, xx] = IDX[GOLD[1]]
        # betis
        for i in range(2):
            y = 28 + bob + i
            xx = base_x + step // 2
            if 0 <= xx < W: img[y, xx] = IDX[GOLD[0]]
        # cakar 3 jari
        for k in (-1, 0, 1):
            xx = base_x + step + k
            if 0 <= xx < W: img[30, xx] = IDX[GOLD[0]]

    # outline 1 px mengelilingi seluruh siluet
    m = img != EMPTY
    out = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out |= np.roll(m, (dy, dx), (0, 1))
    out &= ~m
    img[out] = IDX[INK]
    return img


def sheet(frames=(0, 1, 2, 3, 4)) -> Image.Image:
    imgs = [body_frame(f) for f in frames]
    wide = np.zeros((H, W * len(imgs)), dtype=np.uint8)
    for i, im in enumerate(imgs):
        wide[:, i * W:(i + 1) * W] = im
    p = Image.frombytes("P", (wide.shape[1], wide.shape[0]), wide.tobytes())
    flat = [c for col in PAL for c in col]
    p.putpalette(flat + [0] * (768 - len(flat)))
    return p.resize((p.width * S, p.height * S), Image.NEAREST)


def main(out="/tmp/sprite16-sheet.png"):
    sh = sheet()
    sh.save(out)
    a = np.array(sh.convert("RGB"))
    blok_ok = sum(1 for y in range(0, a.shape[0], S) for x in range(0, a.shape[1], S)
                  if (a[y:y + S, x:x + S].reshape(-1, 3) == a[y, x]).all())
    tot = (a.shape[0] // S) * (a.shape[1] // S)
    satu = body_frame(0)
    warna = len({int(v) for v in np.unique(satu) if v})
    tinggi = int((satu != 0).any(axis=1).sum())
    print(f"sheet      : {sh.width}×{sh.height} (5 frame {W}×{H} @ ×{S})")
    print(f"warna/frame: {warna} (palet {len(PAL)})")
    print(f"tinggi siluet: {tinggi}/{H} px")
    print(f"integer    : {blok_ok}/{tot} blok {S}×{S} seragam ({blok_ok/tot*100:.1f}%)")
    print(f"berkas     : {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/sprite16-sheet.png")
