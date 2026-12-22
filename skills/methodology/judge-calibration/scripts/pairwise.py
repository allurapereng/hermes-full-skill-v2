#!/usr/bin/env python3
"""pairwise.py — jalankan N perbandingan A/B seperti juri, laporkan win rate + selang.

Kenapa berpasangan: juri (dan model apa pun) punya bias posisi — yang ditulis
pertama lebih sering dipilih. Protokol resmi make.fun pun memakai DUA panggilan
per pertandingan, satu di tiap urutan, lalu skor = rata-rata. Alat ini meniru itu:
tiap percobaan, urutan A/B diacak, dan bias posisi dilaporkan terpisah.

Juri dipanggil lewat perintah yang menerima dua berkas:
  --juri 'python3 juri_stub.py'
Juri harus mencetak "A" atau "B" (boleh diikuti ",margin N" dengan N 1..5).
Berkas A dan B diberikan sebagai argumen terakhir.

Pemakaian:
  pairwise.py --a out/v7.png --b out/v9.png --n 12 --juri 'python3 juri_stub.py'
  pairwise.py --a a.txt --b b.txt --n 8 --juri 'python3 ~/makefun/ai3.py glm --berkas' --json
  pairwise.py --a a --b b --n 6 --kering        # hanya cetak jadwal, tanpa juri

Keluaran: win rate A, selang Wilson 95%, bias posisi (fraksi pemenang = yang
ditulis pertama), dan skor rata-rata ala make.fun (0,5 + margin/10).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import shlex
import subprocess
import sys


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    tengah = (p + z * z / (2 * n)) / d
    tepi = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, tengah - tepi), min(1.0, tengah + tepi))


def panggil(juri: str, berkas_a: str, berkas_b: str) -> tuple[str, int]:
    out = subprocess.run(shlex.split(juri) + [berkas_a, berkas_b],
                         capture_output=True, text=True, timeout=600)
    teks = (out.stdout or "") + (out.stderr or "")
    m = re.search(r"\b([AB])\b", teks)
    if not m:
        raise RuntimeError(f"juri tidak menyebut A/B: {teks.strip()[:160]}")
    menang = m.group(1)
    mm = re.search(r"margin[^0-9]*([1-5])", teks, re.I)
    return menang, int(mm.group(1)) if mm else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Perbandingan berpasangan ala juri.")
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--n", type=int, default=10, help="jumlah percobaan (default 10)")
    ap.add_argument("--juri", help="perintah juri; menerima dua path di akhir")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--kering", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    acak = random.Random(a.seed)
    jadwal = [("A" if acak.random() < 0.5 else "B") for _ in range(a.n)]
    if a.kering:
        print("jadwal (posisi pertama):", "".join(jadwal))
        return 0
    if not a.juri:
        ap.error("butuh --juri (atau --kering)")

    menang_a = 0
    pertama_menang = 0
    skor_a = []
    rinci = []
    for i, posisi_pertama in enumerate(jadwal):
        if posisi_pertama == "A":
            berkas_1, berkas_2, nama_1, nama_2 = a.a, a.b, "A", "B"
        else:
            berkas_1, berkas_2, nama_1, nama_2 = a.b, a.a, "B", "A"
        try:
            pemenang_label, margin = panggil(a.juri, berkas_1, berkas_2)
        except Exception as e:
            rinci.append({"i": i + 1, "galat": f"{type(e).__name__}: {e}"})
            continue
        pemenang = nama_1 if pemenang_label == "A" else nama_2  # label = posisi
        if pemenang == "A":
            menang_a += 1
        if pemenang_label == "A":
            pertama_menang += 1
        nilai_a = 0.5 + (margin / 10 if pemenang == "A" else 0.0)
        if pemenang != "A":
            nilai_a = 1 - (0.5 + margin / 10)
        skor_a.append(nilai_a)
        rinci.append({"i": i + 1, "pertama": posisi_pertama, "menang": pemenang,
                      "margin": margin, "skor_a": round(nilai_a, 3)})

    n = len(skor_a)
    lo, hi = wilson(menang_a, n) if n else (0.0, 1.0)
    hasil = {
        "a": a.a, "b": a.b, "n": n, "menang_a": menang_a,
        "win_rate_a": round(menang_a / n, 3) if n else None,
        "selang95": [round(lo, 3), round(hi, 3)],
        "bias_posisi": round(pertama_menang / n, 3) if n else None,
        "skor_a_rata": round(sum(skor_a) / n, 3) if n else None,
        "rinci": rinci,
    }
    if a.json:
        print(json.dumps(hasil, ensure_ascii=False, indent=1))
    else:
        print(f"A={a.a} vs B={a.b} · {n} percobaan")
        print(f"  menang A: {menang_a}/{n} = {hasil['win_rate_a']} "
              f"(selang 95% {hasil['selang95'][0]}–{hasil['selang95'][1]})")
        print(f"  bias posisi (yang ditulis pertama menang): {hasil['bias_posisi']}")
        print(f"  skor A rata-rata ala make.fun (0,5+margin/10): {hasil['skor_a_rata']}")
        if n and hasil["selang95"][0] <= 0.5 <= hasil["selang95"][1]:
            print("  KESIMPULAN: TIDAK BISA DIBEDAKAN (selang memuat 0,5) — "
                  "jangan klaim perbaikan")
        elif hasil["win_rate_a"] > 0.5:
            print("  KESIMPULAN: A lebih baik pada sampel ini")
        else:
            print("  KESIMPULAN: B lebih baik pada sampel ini")
    return 0


if __name__ == "__main__":
    sys.exit(main())
