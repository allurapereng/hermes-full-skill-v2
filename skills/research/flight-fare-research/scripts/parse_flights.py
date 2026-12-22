#!/usr/bin/env python3
"""Parse dump innerText halaman Google Flights -> daftar penerbangan terurut harga.

Alur pakai:
  1) Di browser:  js("document.body.innerText")  lalu simpan hasilnya ke berkas dump.txt
  2) python3 parse_flights.py dump.txt [--n 8]

Kenapa tidak mencari pola satu-baris: di DOM Google Flights jam, maskapai, durasi, transit, dan harga
berada di BARIS-BARIS TERPISAH. Pemisah antar jam adalah satu baris berisi hanya '-'
(U+2013). Harga memakai NBSP (U+00A0) sehingga normalisasi wajib sebelum regex.
"""

import json
import re
import sys

MSK = [
    "Saudia", "Saudi Arabian Airlines", "flynas", "flyadeal", "Emirates", "Qatar Airways", "Etihad",
    "Turkish Airlines", "Oman Air", "Kuwait Airways", "Gulf Air", "EgyptAir", "Royal Jordanian",
    "Malaysia Airlines", "Garuda Indonesia", "Indonesia AirAsia", "AirAsia", "Batik Air", "Scoot",
    "Singapore Airlines", "Thai Airways", "Thai Lion Air", "Air Arabia", "Jazeera Airways", "Flydubai",
    "Citilink", "Lion Air", "Super Air Jet", "VietJet Air", "Jetstar", "IndiGo", "Air India",
    "Cathay Pacific", "China Southern", "China Eastern", "SriLankan Airlines", "Vietnam Airlines",
    "KLM", "ITA Airways", "British Airways",
]

JAM = re.compile(r"^\d{1,2}\.\d{2}(\+\d)?$")
HARGA = re.compile(r"^Rp\s*[\d.]+$")
DUR = re.compile(r"^\d+ jam")
TRANSIT = re.compile(r"^(Nonstop|\d+ (kali transit|transit|perhentian))$")
DASH = "\u2013"
NBSP = "\u00a0"


def parse(teks, n=8):
    teks = teks.replace(NBSP, " ")            # NBSP -> spasi; tanpa ini HARGA tidak pernah cocok
    L = [x.strip() for x in teks.split("\n") if x.strip()]
    out = []
    for i, l in enumerate(L):
        if l != DASH or i == 0 or i + 1 >= len(L):
            continue
        j1, j2 = L[i - 1], L[i + 1]
        if not (JAM.match(j1) and JAM.match(j2)):
            continue
        blok = L[i + 1:i + 18]
        harga = 0
        for c in blok:
            m = HARGA.match(c)
            if m:
                harga = int(m.group(1).replace(".", ""))
                break
        if not harga:
            continue
        out.append({
            "maskapai": next((c for c in blok if c in MSK), ""),
            "jam": "%s%s%s" % (j1, DASH, j2),
            "durasi": next((c for c in blok if DUR.match(c)), ""),
            "transit": next((c for c in blok if TRANSIT.match(c)), ""),
            "detail": next((c for c in blok if re.match(r"^\d+ jam( \d+ mnt)? [A-Z]{3}$", c)), ""),
            "harga": harga,
            "rp": "Rp {:,}".format(harga).replace(",", "."),
        })
    seen, uniq = set(), []
    for r in out:
        k = (r["maskapai"], r["jam"], r["harga"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)
    return sorted(uniq, key=lambda r: r["harga"])[:n]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    n = 8
    if "--n" in sys.argv:
        n = int(sys.argv[sys.argv.index("--n") + 1])
    teks = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    rows = parse(teks, n)
    if not rows:
        print("0 baris terbaca - NBSP belum dinormalisasi? halaman belum ter-render? harga ada di sub-halaman 'Termurah'?")
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
