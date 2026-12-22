#!/usr/bin/env python3
"""Katalog simbol berita — flat vector, digambar dengan PIL (tanpa file aset).

Dipakai entri news-image make.fun: satu simbol tegas per cerita, 2–3 warna,
tanpa gradasi, tanpa bayangan. Ukuran asli 96x96; bisa diperbesar (×2) tanpa
kehilangan ketajaman karena semua bentuk digambar ulang pada ukuran itu.

    from simbol import gambar, SIMBOL
    gambar("misil", 96, "misil.png")            # satu simbol
    gambar("grid", 0, "katalog.png")            # contact sheet semua simbol

Gaya (diukur dari halaman juara news-image 98,74 / 98,65):
  latar      krem #F7F2E4 (blok warna penuh per kartu)
  tinta      navy #0C2A46
  aksen 1    merah #C53417 (konflik)
  aksen 2    mustard #E0B23A (ekonomi)
  aksen 3    hijau #1F6B3A (naik/konfirmasi)
  bentuk     poligon/persegi bulat, satu bidang per objek, tanpa outline tebal
"""
from __future__ import annotations

from PIL import Image, ImageDraw

W = H = 96
KREM = (247, 242, 228)
NAVY = (12, 42, 70)
MERAH = (197, 52, 23)
MUSTARD = (224, 178, 58)
HIJAU = (31, 107, 58)
ABU = (148, 163, 184)
PUTIH = (255, 255, 255)
BIRU = (56, 132, 189)


def _kanvas(latar=KREM):
    im = Image.new("RGB", (W, H), latar)
    return im, ImageDraw.Draw(im)


def _poli(d, pts, isi):
    d.polygon(pts, fill=isi)


def misil(d):
    _poli(d, [(18, 62), (66, 14), (78, 26), (30, 74)], NAVY)
    _poli(d, [(66, 14), (78, 26), (70, 34), (58, 22)], MERAH)
    _poli(d, [(18, 62), (30, 74), (14, 78)], MUSTARD)
    _poli(d, [(40, 52), (52, 64), (44, 72), (32, 60)], MERAH)


def drone(d):
    d.rounded_rectangle((36, 40, 60, 56), 4, fill=NAVY)
    for (x, y) in [(18, 22), (78, 22), (18, 74), (78, 74)]:
        d.ellipse((x - 11, y - 5, x + 11, y + 5), fill=ABU)
        d.line((48, 48, x, y), fill=NAVY, width=3)
    d.ellipse((43, 44, 53, 54), fill=MERAH)


def tank(d):
    d.rounded_rectangle((14, 56, 82, 74), 5, fill=NAVY)
    for x in range(20, 78, 12):
        d.ellipse((x, 62, x + 10, 72), fill=ABU)
    d.rounded_rectangle((26, 44, 62, 58), 3, fill=HIJAU)
    d.rectangle((60, 48, 88, 52), fill=NAVY)


def kapal(d):
    _poli(d, [(12, 62), (84, 62), (72, 78), (24, 78)], NAVY)
    d.rectangle((46, 30, 54, 62), fill=NAVY)
    _poli(d, [(30, 34), (66, 34), (60, 46), (36, 46)], ABU)
    d.rectangle((52, 20, 56, 30), fill=MERAH)


def kapal_selam(d):
    d.ellipse((14, 42, 82, 70), fill=NAVY)
    d.rounded_rectangle((42, 26, 56, 44), 3, fill=NAVY)
    d.rectangle((46, 14, 50, 26), fill=ABU)
    d.ellipse((26, 50, 38, 62), fill=PUTIH)
    d.ellipse((32, 54, 38, 60), fill=MERAH)


def grafik_naik(d):
    d.rectangle((18, 66, 28, 80), fill=ABU)
    d.rectangle((32, 52, 42, 80), fill=ABU)
    d.rectangle((46, 40, 56, 80), fill=NAVY)
    d.rectangle((60, 26, 70, 80), fill=NAVY)
    _poli(d, [(62, 20), (86, 30), (66, 34)], HIJAU)


def grafik_turun(d):
    d.rectangle((18, 26, 28, 80), fill=NAVY)
    d.rectangle((32, 40, 42, 80), fill=NAVY)
    d.rectangle((46, 54, 56, 80), fill=ABU)
    d.rectangle((60, 66, 70, 80), fill=ABU)
    _poli(d, [(62, 78), (86, 60), (68, 56)], MERAH)


def lingkaran_data(d):
    for i, c in enumerate((MERAH, MUSTARD, HIJAU, BIRU)):
        d.pieslice((16, 16, 80, 80), start=i * 90, end=(i + 1) * 90, fill=c)
    d.ellipse((40, 40, 56, 56), fill=KREM)


def palu(d):
    # gavel: kepala kayu besar + gagang miring + blok suara
    d.rounded_rectangle((16, 66, 80, 78), 4, fill=NAVY)
    _poli(d, [(30, 54), (52, 22), (78, 32), (56, 60)], MUSTARD)
    d.rounded_rectangle((20, 46, 40, 62), 3, fill=(150, 96, 40))


def timbangan(d):
    d.rectangle((46, 20, 50, 76), fill=NAVY)
    d.rectangle((22, 76, 74, 82), fill=NAVY)
    d.rectangle((20, 30, 76, 34), fill=NAVY)
    for x in (22, 62):
        _poli(d, [(x, 34), (x + 12, 34), (x + 8, 48), (x + 4, 48)], ABU)


def gedung(d):
    d.rectangle((22, 34, 74, 82), fill=NAVY)
    _poli(d, [(18, 34), (78, 34), (48, 16)], MUSTARD)
    for y in (44, 56, 68):
        for x in (30, 42, 54, 66):
            d.rectangle((x, y, x + 6, y + 6), fill=KREM)


def dokumen(d):
    d.rectangle((26, 16, 70, 82), fill=PUTIH)
    d.rectangle((26, 16, 70, 82), outline=NAVY, width=3)
    for y in (32, 44, 56, 68):
        d.rectangle((34, y, 62, y + 4), fill=ABU)
    d.ellipse((52, 58, 68, 74), fill=MERAH)


def tetes(d):
    _poli(d, [(48, 12), (68, 44), (68, 60), (48, 78), (28, 60), (28, 44)], BIRU)
    d.ellipse((40, 50, 50, 60), fill=PUTIH)


def api(d):
    _poli(d, [(48, 12), (66, 40), (62, 62), (48, 82), (34, 62), (30, 40)], MERAH)
    _poli(d, [(48, 34), (58, 54), (48, 74), (38, 54)], MUSTARD)


def asap(d):
    # kepulan naik: tiga gumpalan mengecil ke atas
    # cerobong + asap keluar (supaya tidak terbaca botol)
    d.rectangle((26, 62, 44, 86), fill=(120, 96, 78))
    d.rectangle((22, 58, 48, 64), fill=(94, 74, 60))
    for (cx, cy, r, c) in [(56, 46, 13, (150, 160, 172)), (70, 30, 10, (176, 184, 194)), (80, 18, 7, (198, 205, 213))]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    d.rectangle((14, 86, 82, 90), fill=NAVY)


def bendera(d):
    d.rectangle((26, 14, 32, 82), fill=NAVY)
    _poli(d, [(32, 18), (78, 30), (32, 44)], MERAH)


def kereta(d):
    d.rounded_rectangle((16, 40, 80, 70), 6, fill=NAVY)
    d.rectangle((24, 46, 44, 58), fill=KREM)
    d.rectangle((52, 46, 72, 58), fill=KREM)
    d.ellipse((22, 68, 36, 82), fill=ABU)
    d.ellipse((60, 68, 74, 82), fill=ABU)
    d.rectangle((16, 34, 80, 40), fill=MERAH)


def pesawat(d):
    # siluet pesawat penumpang: badan + sayap + ekor
    d.rounded_rectangle((10, 44, 86, 56), 6, fill=NAVY)
    _poli(d, [(40, 44), (58, 44), (44, 16), (34, 16)], ABU)
    _poli(d, [(40, 56), (58, 56), (44, 82), (34, 82)], ABU)
    _poli(d, [(74, 44), (86, 30), (86, 44)], NAVY)
    d.ellipse((16, 46, 24, 54), fill=KREM)


def mikrofon(d):
    d.rounded_rectangle((38, 14, 58, 56), 10, fill=NAVY)
    d.arc((26, 34, 70, 74), start=0, end=180, fill=ABU, width=5)
    d.rectangle((46, 70, 50, 82), fill=NAVY)
    d.rectangle((34, 80, 62, 86), fill=NAVY)


def chip(d):
    d.rounded_rectangle((26, 26, 70, 70), 4, fill=NAVY)
    d.rounded_rectangle((38, 38, 58, 58), 2, fill=MUSTARD)
    for i in range(4):
        x = 30 + i * 12
        d.rectangle((x, 16, x + 5, 26), fill=ABU)
        d.rectangle((x, 70, x + 5, 80), fill=ABU)
        d.rectangle((16, x, 26, x + 5), fill=ABU)
        d.rectangle((70, x, 80, x + 5), fill=ABU)


def bola(d):
    d.ellipse((12, 12, 84, 84), fill=PUTIH)
    d.ellipse((12, 12, 84, 84), outline=NAVY, width=3)
    d.ellipse((40, 40, 56, 56), fill=NAVY)
    for (x, y) in [(30, 26), (66, 30), (26, 66), (62, 68)]:
        _poli(d, [(x, y), (x + 12, y + 4), (x + 8, y + 14), (x - 2, y + 10)], NAVY)
    d.arc((18, 18, 78, 78), start=200, end=340, fill=ABU, width=2)


def orang(d):
    # siluet manusia (bukan stik): kepala, bahu, badan, dua kaki
    d.ellipse((38, 12, 58, 32), fill=NAVY)
    _poli(d, [(34, 34), (62, 34), (66, 60), (56, 60), (54, 84), (44, 84), (42, 60), (30, 60)], HIJAU)
    d.rectangle((30, 36, 36, 56), fill=HIJAU)
    d.rectangle((60, 36, 66, 56), fill=HIJAU)


def kotak_suara(d):
    d.rectangle((16, 20, 80, 76), fill=PUTIH)
    d.rectangle((16, 20, 80, 76), outline=NAVY, width=3)
    for x in (30, 42, 54, 66):
        d.rectangle((x, 44, x + 6, 64), fill=MERAH)


def pin_peta(d):
    d.ellipse((28, 12, 68, 52), fill=MERAH)
    _poli(d, [(36, 46), (60, 46), (48, 84)], MERAH)
    d.ellipse((42, 26, 54, 38), fill=PUTIH)


def kilat(d):
    _poli(d, [(54, 10), (30, 50), (46, 50), (38, 86), (68, 42), (50, 42)], MUSTARD)


def virus(d):
    d.ellipse((28, 28, 68, 68), fill=MERAH)
    for a in range(0, 360, 45):
        import math
        x = 48 + 26 * math.cos(math.radians(a))
        y = 48 + 26 * math.sin(math.radians(a))
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=NAVY)
    d.ellipse((40, 40, 44, 44), fill=PUTIH)
    d.ellipse((52, 48, 56, 52), fill=PUTIH)


def ombak(d):
    # gelombang pecah: badan air + crest putih + buih
    _poli(d, [(8, 74), (24, 44), (44, 40), (62, 50), (88, 46), (88, 82), (8, 82)], BIRU)
    _poli(d, [(24, 44), (40, 38), (56, 46), (40, 52)], PUTIH)
    d.ellipse((58, 34, 72, 46), fill=PUTIH)
    d.ellipse((74, 40, 84, 50), fill=PUTIH)


def rumah(d):
    d.rectangle((26, 46, 70, 82), fill=NAVY)
    _poli(d, [(20, 48), (48, 22), (76, 48)], MERAH)
    d.rectangle((42, 62, 54, 82), fill=KREM)


def truk(d):
    d.rectangle((12, 44, 52, 74), fill=NAVY)
    d.rectangle((52, 54, 76, 74), fill=ABU)
    d.rectangle((58, 58, 70, 66), fill=KREM)
    for x in (20, 60):
        d.ellipse((x, 70, x + 14, 84), fill=NAVY)


SIMBOL = {
    "misil": misil, "drone": drone, "tank": tank, "kapal": kapal, "kapal_selam": kapal_selam,
    "grafik_naik": grafik_naik, "grafik_turun": grafik_turun, "lingkaran_data": lingkaran_data,
    "palu": palu, "timbangan": timbangan, "gedung": gedung, "dokumen": dokumen,
    "tetes": tetes, "api": api, "asap": asap, "bendera": bendera, "kereta": kereta,
    "pesawat": pesawat, "mikrofon": mikrofon, "chip": chip, "bola": bola, "orang": orang,
    "kotak_suara": kotak_suara, "pin_peta": pin_peta, "kilat": kilat, "virus": virus,
    "ombak": ombak, "rumah": rumah, "truk": truk,
}

PETUNJUK = {
    "misil": "serangan rudal, eskalasi", "drone": "serangan udara, perang drone",
    "tank": "invasi darat, militer", "kapal": "blokade laut, pelayaran",
    "kapal_selam": "nuklir bawah laut, armada", "grafik_naik": "pasar naik, inflasi",
    "grafik_turun": "resesi, saham turun", "lingkaran_data": "hasil pemilu, pangsa",
    "palu": "putusan hakim, sidang", "timbangan": "hukum, keadilan",
    "gedung": "parlemen, pemerintahan", "dokumen": "kesepakatan, kebijakan",
    "tetes": "air bersih, vaksin, hujan", "api": "kebakaran, konflik",
    "asap": "ledakan, pabrik, polusi", "bendera": "diplomasi, negara",
    "kereta": "transportasi, mogok", "pesawat": "penerbangan, evakuasi",
    "mikrofon": "konferensi pers, pidato", "chip": "teknologi, semikonduktor",
    "bola": "olahraga", "orang": "sosial, tenaga kerja",
    "kotak_suara": "pemilu, voting", "pin_peta": "lokasi kejadian",
    "kilat": "energi, pemadaman", "virus": "wabah, kesehatan",
    "ombak": "banjir, laut", "rumah": "perumahan, gempa",
    "truk": "logistik, pasokan",
}


def gambar(nama: str, ukuran: int = 96, keluar: str | None = None):
    if nama == "grid":
        kolom, baris = 6, 5
        sel = 120
        im = Image.new("RGB", (kolom * sel, baris * sel), (255, 255, 255))
        dr = ImageDraw.Draw(im)
        for i, (n, fn) in enumerate(SIMBOL.items()):
            tile = Image.new("RGB", (W, H), KREM)
            fn(ImageDraw.Draw(tile))
            x, y = (i % kolom) * sel, (i // kolom) * sel
            im.paste(tile, (x + 12, y + 12))
            dr.text((x + 12, y + 112 - 12), n[:16], fill=(30, 30, 30))
        if keluar:
            im.save(keluar)
        return im
    im = Image.new("RGB", (W, H), KREM)
    SIMBOL[nama](ImageDraw.Draw(im))
    if ukuran and ukuran != W:
        im = im.resize((ukuran, ukuran), Image.LANCZOS)
    if keluar:
        im.save(keluar)
    return im


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "grid":
        gambar("grid", 0, sys.argv[2] if len(sys.argv) > 2 else "katalog-simbol.png")
        print("katalog-simbol.png")
    elif len(sys.argv) > 1:
        gambar(sys.argv[1], 96, sys.argv[2] if len(sys.argv) > 2 else f"{sys.argv[1]}.png")
        print(sys.argv[2] if len(sys.argv) > 2 else f"{sys.argv[1]}.png")
    else:
        print("\n".join(f"{k:14} {PETUNJUK.get(k,'')}" for k in SIMBOL))
