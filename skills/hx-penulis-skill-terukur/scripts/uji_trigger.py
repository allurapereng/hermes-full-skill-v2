#!/usr/bin/env python3
"""uji_trigger.py — ukur daya pilih skill lewat `hermes -z` (tanpa claude CLI).

Setiap prompt dijalankan terpisah; jawaban dinormalisasi ke nama skill yang
disebut, lalu dibandingkan dengan target. Pemicu harus >=4/5 memilih target,
prompt mirip harus 0/3 memilih target.

Pakai:
  python3 uji_trigger.py --target hx-nama-skill --pemicu pemicu.txt --mirip mirip.txt
Berkas: satu prompt per baris, abaikan baris kosong/#.
Keluar 0 bila ambang terpenuhi, 1 bila tidak.
"""
import argparse
import re
import subprocess
import sys


def baca(p):
    return [l.strip() for l in open(p) if l.strip() and not l.startswith("#")]


def tanya(prompt: str) -> str:
    for _ in range(2):  # router kadang lambat; satu percobaan ulang
        try:
            r = subprocess.run(
                ["hermes", "-z", f"Sebutkan HANYA nama skill: {prompt}"],
                capture_output=True, text=True, timeout=180,
            )
            return (r.stdout or "") + (r.stderr or "")
        except subprocess.TimeoutExpired:
            continue
    return "(timeout)"


def pilih(teks: str) -> str:
    m = re.findall(r"\bhx-[a-z0-9-]+", teks.lower())
    return m[0] if m else "(kosong)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--pemicu", required=True)
    ap.add_argument("--mirip", required=True)
    a = ap.parse_args()
    hasil = []
    for label, berkas, harap in (("pemicu", a.pemicu, True), ("mirip", a.mirip, False)):
        for p in baca(berkas):
            got = pilih(tanya(p))
            ok = (got == a.target) if harap else (got != a.target)
            hasil.append(ok)
            print(f"[{'OK ' if ok else 'SALAH'}] {label}: {p} -> {got}")
    pemicu_ok = sum(hasil[: len(baca(a.pemicu))])
    mirip_ok = sum(hasil[len(baca(a.pemicu)):])
    print(f"SKOR pemicu {pemicu_ok}/{len(baca(a.pemicu))} · mirip-bersih {mirip_ok}/{len(baca(a.mirip))}")
    return 0 if pemicu_ok >= 4 and mirip_ok == len(baca(a.mirip)) else 1


if __name__ == "__main__":
    sys.exit(main())
