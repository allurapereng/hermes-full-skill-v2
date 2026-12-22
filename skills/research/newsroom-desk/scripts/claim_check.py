#!/usr/bin/env python3
"""claim_check.py — setiap ANGKA di tulisan harus punya sumber; ini yang memeriksa.

Cara kerja:
  1. Ambil semua angka bersatuan dari draf (persen, juta/ribu, dolar, USDC, ms, KB,
     orang, hari, jam, km, suhu) beserta kalimat yang memuatnya.
  2. Cari angka itu di berkas bukti (feed JSONL, catatan, transkrip).
  3. Laporkan per angka: ada di berapa sumber, dan siapa yang tidak punya sumber.
  4. Aturan dua sumber: angka tanpa sumber = HARAM dimuat; satu sumber = boleh
     ditulis dengan atribusi ("menurut X"); dua sumber atau dokumen primer = aman
     ditulis sebagai fakta.

Pemakaian:
  claim_check.py --draf berita.md --bukti kandidat.jsonl feed2.json
  claim_check.py --draf berita.md --bukti 'arsip/*.jsonl' --json
  claim_check.py --draf berita.md                  # hanya daftar angka + kalimat

Keluar 0 selalu; 1 bila --ketat dan ada angka tanpa sumber.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from collections import OrderedDict

SATUAN = (r"(%|persen|juta|ribu|miliar|triliun|dolar|USD|USDC|IDR|Rp|ms|detik|dtk|"
          r"menit|jam|hari|minggu|bulan|tahun|orang|jiwa|korban|kasus|kepala|rumah|"
          r"sekolah|hektar|meter|unit|poin|entri|baris|berkas|KB|MB|GB|km|kg|ton|"
          r"derajat|°C|kali|x\b)")
RE_ANGKA = re.compile(r"(?<![\w.])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)"
                      r"\s*" + SATUAN, re.I)
RE_KALIMAT = None   # kalimat dipecah manual: '1.240' bukan akhir kalimat


def normal(x: str) -> str:
    """'1.234,5' dan '1,234.5' -> '1234.5' (titik ribuan dibuang)."""
    x = x.strip()
    if re.match(r"^\d{1,3}(\.\d{3})+(,\d+)?$", x):
        return x.replace(".", "").replace(",", ".")
    if re.match(r"^\d{1,3}(,\d{3})+(\.\d+)?$", x):
        return x.replace(",", "")
    return x.replace(",", ".")


def _batas_kalimat(teks: str) -> list[tuple[int, int]]:
    """Batas kalimat; titik di antara dua angka ('1.240') TIDAK memutus kalimat."""
    batas, awal, n = [], 0, len(teks)
    for i, ch in enumerate(teks):
        if ch in ".!?\n":
            nxt = teks[i + 1] if i + 1 < n else ""
            prv = teks[i - 1] if i else ""
            if nxt and not nxt.isspace():
                continue                      # 1.240 / 3.5 / versi 1.2.3
            if ch == "." and prv.isdigit() and nxt.isdigit():
                continue
            batas.append((awal, i + 1))
            awal = i + 1
    if awal < n:
        batas.append((awal, n))
    return batas


def kalimat_dari(teks: str, posisi: int) -> str:
    for a, b in _batas_kalimat(teks):
        if a <= posisi < b:
            return re.sub(r"\s+", " ", teks[a:b]).strip()[:180]
    return teks[max(0, posisi - 80):posisi + 80]


def angka_di(teks: str) -> list[tuple[str, str, str]]:
    """-> [(angka_normal, satuan, kalimat)]"""
    hasil = []
    for m in RE_ANGKA.finditer(teks):
        hasil.append((normal(m.group(1)), m.group(2).strip(), kalimat_dari(teks, m.start())))
    return hasil


def baca_bukti(pola: list[str]) -> dict[str, list[str]]:
    """-> {angka_normal: [nama berkas, ...]} dari semua berkas bukti."""
    indeks: dict[str, list[str]] = {}
    berkas = []
    for p in pola:
        berkas.extend(sorted(glob.glob(p)) or ([p] if "*" not in p else []))
    for b in berkas:
        try:
            teks = open(b, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in re.finditer(r"(?<![\w.])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)", teks):
            n = normal(m.group(1))
            daftar = indeks.setdefault(n, [])
            if b not in daftar:
                daftar.append(b)
    return indeks


def main() -> int:
    ap = argparse.ArgumentParser(description="Periksa angka di draf terhadap bukti.")
    ap.add_argument("--draf", required=True)
    ap.add_argument("--bukti", nargs="*", default=[])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ketat", action="store_true", help="exit 1 bila ada angka tanpa sumber")
    a = ap.parse_args()

    with open(a.draf, encoding="utf-8", errors="replace") as f:
        draf = f.read()
    indeks = baca_bukti(a.bukti) if a.bukti else {}

    baris = OrderedDict()   # angka+satuan -> data (dedup, urutan muncul)
    for n, sat, kal in angka_di(draf):
        kunci = f"{n} {sat}".strip()
        if kunci in baris:
            continue
        sumber = indeks.get(n, [])
        baris[kunci] = {
            "angka": n, "satuan": sat, "kalimat": kal,
            "sumber": sumber, "jumlah_sumber": len(sumber),
            "status": ("TANPA SUMBER" if not sumber else
                       "DUA+ SUMBER" if len(sumber) >= 2 else "SATU SUMBER"),
        }

    hasil = list(baris.values())
    tanpa = [h for h in hasil if h["jumlah_sumber"] == 0]
    if a.json:
        print(json.dumps({"draf": a.draf, "jumlah_angka": len(hasil),
                          "tanpa_sumber": len(tanpa), "baris": hasil},
                         ensure_ascii=False, indent=1))
    else:
        print(f"DRAF {a.draf}: {len(hasil)} angka bersatuan, "
              f"{len(tanpa)} tanpa sumber dari {len(a.bukti)} pola bukti")
        for h in hasil:
            print(f"  [{h['status']:12s}] {h['angka']} {h['satuan']:8s} "
                  f"({h['jumlah_sumber']} sumber) · {h['kalimat'][:100]}")
        if tanpa:
            print("\nANGKA YANG BELUM PUNYA SUMBER (jangan dimuat sebagai fakta):")
            for h in tanpa:
                print(f"  - {h['angka']} {h['satuan']} · {h['kalimat'][:120]}")
    return 1 if (a.ketat and tanpa) else 0


if __name__ == "__main__":
    sys.exit(main())
