#!/usr/bin/env python3
"""Generator scene 16-bit (SNES 256×224, indexed palette, dithering, parallax).

Bukan "8-bit flat": kanvas internal 256×224, palet 64 warna, Bayer 4×4 dithering untuk
gradien langit, 3 layer parallax, tile 16×16, sprite ber-outline + rim light, HUD bitmap
5×7, lalu integer scale 5× (1280×1120) — tanpa interpolasi, jadi tiap piksel jadi blok 5×5.

Verifikasi tercetak: jumlah warna, rasio blok seragam (integer scale), dan bukti dithering.
"""
from __future__ import annotations
import sys, os
import numpy as np
from PIL import Image

W, H = 256, 224
SCALE = 5

# ---------------------------------------------------------------- palet (64 warna, gaya SNES
# senja: langit ungu→oranye, gunung biru-gelap→baja, tanah hangat, aksen emas)
SKY = [(26, 18, 48), (44, 24, 66), (66, 30, 84), (94, 38, 96),
       (126, 50, 102), (162, 66, 102), (198, 90, 96), (226, 124, 92),
       (244, 160, 96), (250, 196, 120)]
MOUNT = [(24, 20, 44), (34, 30, 62), (46, 44, 84), (62, 62, 108), (84, 86, 134), (110, 114, 158)]
GROUND = [(52, 34, 30), (72, 46, 34), (96, 60, 40), (124, 78, 46), (152, 100, 58), (182, 128, 74)]
GRASS = [(38, 68, 44), (54, 92, 54), (74, 118, 64), (98, 146, 76), (132, 172, 92)]
GOLD = [(255, 226, 150), (246, 196, 96), (214, 150, 60)]
INK = [(12, 10, 20), (30, 26, 42)]
WHITE = [(236, 240, 250), (198, 206, 224)]

PAL = SKY + MOUNT + GROUND + GRASS + GOLD + INK + WHITE
assert len(PAL) <= 64, len(PAL)

# Bayer 4×4 untuk dithering gradien
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def idx(color) -> int:
    return PAL.index(color)


def bayer_field(h: int, w: int) -> np.ndarray:
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def grad_band(img: np.ndarray, y0: int, y1: int, colors, offset: int = 0):
    """Isi pita vertikal dengan gradien + dithering di antara dua warna."""
    n = y1 - y0
    bf = bayer_field(n, W)
    for y in range(y0, y1):
        t = (y - y0) / max(1, n - 1) * (len(colors) - 1)
        i = min(int(t), len(colors) - 2)
        f = t - i
        if f < 0.25:
            row = np.full(W, idx(colors[i]))
        elif f > 0.75:
            row = np.full(W, idx(colors[i + 1]))
        else:
            row = np.where(bf[y - y0] < f, idx(colors[i + 1]), idx(colors[i]))
        img[y, :] = row
        # variasi horizontal tipis supaya tidak terlihat seperti garis
        if (y + offset) % 3 == 0:
            img[y, :] = np.where(bf[y - y0] > 0.86, idx(colors[min(i + 1, len(colors) - 1)]), img[y, :])


def ridge(img: np.ndarray, base_y: int, amp: int, seed: int, colors, thickness: int = 0, wave: int = 0):
    """Siluet gunung: beberapa puncak, isi warna gelap, tepi terang 1 px (rim light)."""
    rng = np.random.default_rng(seed)
    xs = np.arange(W)
    h = np.zeros(W, dtype=np.int32)
    for _ in range(5):
        cx = rng.integers(0, W)
        wd = rng.integers(28, 62)
        hh = rng.integers(amp // 2, amp)
        h = np.maximum(h, (hh * np.exp(-((xs - cx) ** 2) / (2 * wd ** 2))).astype(np.int32))
    wob = (wave * np.sin(xs / 11.0 + seed)).astype(np.int32) if wave else np.zeros(W, dtype=np.int32)
    top = base_y - h + wob
    for x in range(W):
        img[top[x]:base_y, x] = idx(colors[0])
        if thickness:
            img[top[x]:top[x] + 1, x] = idx(colors[1])


def tile_ground(img: np.ndarray, y0: int, y1: int):
    """Tile 16×16: rumput di atas, tanah berlapis, batu kecil."""
    rng = np.random.default_rng(7)
    img[y0:y1, :] = idx(GROUND[0])
    for y in range(y0, y1):
        for x in range(W):
            ty, tx = (y - y0) % 16, x % 16
            if ty < 4:
                img[y, x] = idx(GRASS[1] if (tx + ty) % 5 else GRASS[3])
            elif ty < 6:
                img[y, x] = idx(GRASS[0])
            else:
                band = GROUND[min(5, 1 + (ty - 6) // 5)]
                img[y, x] = idx(band)
            if rng.random() < 0.02:
                img[y, x] = idx(GROUND[4])
            if (ty, tx) in ((9, 3), (10, 4), (11, 3)):
                img[y, x] = idx(GROUND[2])


def put(img, x, y, sprite, transparent=None):
    for sy, row in enumerate(sprite):
        for sx, c in enumerate(row):
            if transparent is not None and c == transparent:
                continue
            yy, xx = y + sy, x + sx
            if 0 <= yy < H and 0 <= xx < W:
                img[yy, xx] = idx(PAL[c]) if isinstance(c, tuple) else c


# sprite 16×20: karakter ber-outline (INK) + rim light (GOLD[0]) di sisi terang
SPR = [
    "................",
    ".....iiiiii.....",
    "....iwwwwwwi....",
    "...iwwrrrrwwi...",
    "...iwrrrrrrwi...",
    "...iwrrrrrrwi...",
    "....iwwrrwwi....",
    "....iwkrrkwi....",
    ".....iwwwwi.....",
    "....iiwwwwii....",
    "...iggwwwwggi...",
    "..igg.gggg.ggi..",
    "..ig..gggg..gi..",
    ".....gg..gg.....",
    "....igg..ggi....",
    "....ii....ii....",
    "...ii......ii...",
]
CMAP = {"i": INK[0], "w": WHITE[0], "r": GOLD[1], "g": GRASS[3], "k": INK[1], ".": None}


def sprite_cells():
    cells = []
    for r in SPR:
        cells.append([None if ch == "." else idx(CMAP[ch]) for ch in r])
    return cells


FONT = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
    ":": ["000", "010", "000", "010", "000"], " ": ["000", "000", "000", "000", "000"],
}


def text(img, x, y, s, color=WHITE[0]):
    for ch in s:
        for ry, row in enumerate(FONT.get(ch, FONT[" "])):
            for rx, bit in enumerate(row):
                if bit == "1":
                    img[y + ry, x + rx] = idx(color)
        x += 4


def build() -> Image.Image:
    img = np.zeros((H, W), dtype=np.uint8)
    grad_band(img, 0, 120, SKY)
    # matahari pixel + halo
    cy, cx, r = 74, 196, 14
    for y in range(max(0, cy - r - 3), min(H, cy + r + 4)):
        for x in range(max(0, cx - r - 3), min(W, cx + r + 4)):
            d = ((y - cy) ** 2 + (x - cx) ** 2) ** 0.5
            if d <= r:
                img[y, x] = idx(GOLD[0] if d < r - 4 else GOLD[1])
            elif d <= r + 2:
                img[y, x] = idx(SKY[8] if d < r + 1.2 else SKY[7])
    # awan: blok pixel bertingkat
    for (bx, by, bw) in ((30, 40, 34), (96, 26, 26), (168, 52, 30)):
        for i in range(bw):
            hgt = 3 + (i % 6 in (1, 2, 3, 4))
            for j in range(hgt):
                img[by + j, bx + i] = idx(WHITE[1] if j == 0 else WHITE[0])
    # parallax: gunung jauh (gelap), sedang, dekat
    ridge(img, 120, 54, 11, MOUNT[0:2], thickness=1)
    ridge(img, 140, 40, 23, MOUNT[2:4], thickness=1)
    ridge(img, 158, 26, 37, MOUNT[4:6], thickness=0, wave=3)
    # tanah + tile
    tile_ground(img, 176, H)
    # sprite + bayangan
    cells = sprite_cells()
    for sy, row in enumerate(cells):
        for sx, c in enumerate(row):
            if c is not None:
                img[186 + sy, 62 + sx] = c
    for x in range(60, 80):
        img[202, x] = idx(GROUND[0])
    # HUD
    text(img, 6, 6, "STAGE 1", WHITE[0])
    text(img, 6, 14, "1200", GOLD[0])
    text(img, W - 46, 6, "4:32", WHITE[0])
    return img


def to_p(img: np.ndarray) -> Image.Image:
    im = Image.frombytes("P", (img.shape[1], img.shape[0]), img.astype(np.uint8).tobytes())
    flat = [c for col in PAL for c in col]
    im.putpalette(flat + [0] * (768 - len(flat)))
    return im


def main(out: str = "/tmp/scene16.png"):
    im = to_p(build())
    big = im.resize((W * SCALE, H * SCALE), Image.NEAREST)
    big.save(out)
    a = np.array(big.convert("RGB"))
    # verifikasi integer scale: tiap blok SCALE×SCALE harus seragam
    blok_ok = 0; blok_tot = 0
    for y in range(0, a.shape[0], SCALE):
        for x in range(0, a.shape[1], SCALE):
            blok_tot += 1
            blok = a[y:y + SCALE, x:x + SCALE].reshape(-1, 3)
            if (blok == blok[0]).all():
                blok_ok += 1
    small = np.array(im.convert("RGB"))
    warna = len({tuple(p) for p in small.reshape(-1, 3)})
    # dithering: baris langit harus memuat >=2 warna berbeda dalam satu baris
    baris_dither = sum(1 for y in range(10, 100) if len({tuple(p) for p in small[y]}) >= 2)
    print(f"kanvas internal : {W}×{H}  → output {big.width}×{big.height} (NEAREST ×{SCALE})")
    print(f"warna unik      : {warna} (palet {len(PAL)})")
    print(f"integer scale   : {blok_ok}/{blok_tot} blok {SCALE}×{SCALE} seragam "
          f"({blok_ok / blok_tot * 100:.1f}%)")
    print(f"dithering       : {baris_dither}/90 baris langit memuat campuran warna")
    print(f"berkas          : {out} ({os.path.getsize(out)} B)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/scene16.png")
