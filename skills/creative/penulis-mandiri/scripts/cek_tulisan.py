#!/usr/bin/env python3
"""cek_tulisan.py — periksa naskah: kalimat panjang, kata murah, klaim tanpa angka."""
import re, sys
from pathlib import Path

MURAH = ["sangat", "cukup", "mungkin", "sepertinya", "tentu saja", "pada dasarnya", "semoga", "diharapkan"]


def main():
    teks = Path(sys.argv[1]).read_text()
    kal = [k.strip() for k in re.split(r"(?<=[.!?])\s+", teks) if k.strip()]
    panjang = [len(k.split()) for k in kal]
    murah = [(m, teks.lower().count(m)) for m in MURAH if teks.lower().count(m)]
    angka = len(re.findall(r"\d", teks))
    par = [p for p in teks.split("\n\n") if p.strip()]
    print(f"kalimat: {len(kal)} · rata-rata {sum(panjang)/max(len(panjang),1):.1f} kata · terpanjang {max(panjang or [0])}")
    print("kata murah:", murah or "0")
    print(f"kepadatan angka: {angka/max(len(par),1):.2f} per paragraf")
    lulus = not murah and (sum(panjang)/max(len(panjang),1)) < 22 and angka >= len(par)/3
    print("VERDICT:", "LULUS" if lulus else "PERBAIKI")


if __name__ == "__main__":
    main()
