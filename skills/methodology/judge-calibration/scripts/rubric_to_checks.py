#!/usr/bin/env python3
"""rubric_to_checks.py — ubah RULES/kit menjadi checklist yang bisa dicentang.

Yang diambil dari berkas aturan:
  A. GERBANG KERAS   — baris di bawah "## The gate" yang memuat angka/batas
  B. KRITERIA JURI   — daftar bernomor setelah "Rank by these criteria"
  C. MEKANIK SKOR    — kalimat yang menyebut margin / 0,5 / "two calls" / token
  D. CHECKLIST       — kotak centang siap ditempel ke laporan

Pemakaian:
  rubric_to_checks.py RULES.txt
  rubric_to_checks.py RULES.txt --keluar checklist.md
  rubric_to_checks.py ~/makefun/kit-xxx            # cari RULES.txt di dalam kit

Keluar 0 selalu (ini alat baca). Tidak menulis apa pun kecuali --keluar.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

RE_GERBANG = re.compile(r"^\s*[-*]\s*`?([a-z_]+)`?\s*:", re.I)
RE_ANGKA = re.compile(r"(\d[\d.,]*)\s*(?:bytes?|KiB|MiB|files?|entries|screenshots?|"
                      r"minutes?|seconds?|tokens?|%)?", re.I)


def cari_rules(path: str) -> str:
    if os.path.isfile(path):
        return path
    for pola in ("RULES.txt", "*/RULES.txt", "**/RULES.txt"):
        for p in glob.glob(os.path.join(path, pola), recursive=True):
            return p
    raise SystemExit(f"RULES.txt tidak ditemukan di {path}")


def bagian(teks: str, judul: str) -> list[str]:
    """Ambil baris di bawah heading yang memuat `judul` sampai heading berikutnya."""
    hasil, aktif = [], False
    for b in teks.splitlines():
        if b.startswith("#"):
            aktif = judul.lower() in b.lower()
            continue
        if aktif:
            hasil.append(b)
    return hasil


def gerbang(teks: str) -> list[dict]:
    baris = bagian(teks, "the gate")
    out = []
    for b in baris:
        m = RE_GERBANG.match(b)
        if not m:
            continue
        nama = m.group(1)
        angka = [x.group(0).strip() for x in RE_ANGKA.finditer(b)]
        teks_baris = b.strip()
        teks_baris = re.sub(r"^[-*]\s*", "", teks_baris)
        teks_baris = re.sub(r"^`?" + re.escape(nama) + r"`?\s*:\s*", "", teks_baris)
        out.append({"nama": nama, "teks": teks_baris[:400], "angka": angka[:6]})
    return out


def kriteria(teks: str) -> list[str]:
    baris = teks.splitlines()
    mulai = None
    for i, b in enumerate(baris):
        if re.search(r"rank by these criteria", b, re.I):
            mulai = i + 1
            break
    if mulai is None:
        return []
    out = []
    for b in baris[mulai:]:
        if not b.strip():
            if out:
                break
            continue
        m = re.match(r"^\s*(\d+)[.)]\s+(.*)$", b)
        if m:
            out.append(f"{m.group(1)}. {m.group(2).strip()}")
        elif out:
            break
    return out


def mekanik(teks: str) -> list[str]:
    pola = re.compile(r"(margin|0\.5|half|two calls|in each order|1536|1,536|tie|"
                      r"first criterion)", re.I)
    kalimat = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", teks))
    out, terlihat = [], set()
    for k in kalimat:
        if pola.search(k) and len(k) < 400:
            kunci = k[:60]
            if kunci in terlihat:
                continue
            terlihat.add(kunci)
            out.append(k.strip())
    return out[:8]


def sarana_periksa(kriteria_teks: str) -> str:
    t = kriteria_teks.lower()
    if "screenshot" in t:
        return "buka artefak/kontak-sheet yang dibaca juri, bukan kode"
    if "source" in t or "outline" in t or "file" in t:
        return "periksa nama berkas & fungsi di outline (bukan isi penuh)"
    if "playable" in t or "game" in t:
        return "jalankan game, ambil keadaan mulai/main/akhir"
    if "number" in t or "revenue" in t or "value" in t:
        return "hitung ulang angka dari data yang dikirim"
    return "uji langsung terhadap artefak yang dinilai"


def main() -> int:
    ap = argparse.ArgumentParser(description="RULES → checklist gerbang + kriteria.")
    ap.add_argument("path", help="RULES.txt atau folder kit")
    ap.add_argument("--keluar")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    berkas = cari_rules(a.path)
    teks = open(berkas, encoding="utf-8", errors="replace").read()
    g, k, m = gerbang(teks), kriteria(teks), mekanik(teks)

    if a.json:
        import json as J
        print(J.dumps({"berkas": berkas, "gerbang": g, "kriteria": k, "mekanik": m},
                      ensure_ascii=False, indent=1))
        return 0

    baris = [f"# Checklist dari {os.path.basename(berkas)}", "",
             f"Sumber: `{berkas}` · {len(g)} baris gerbang · {len(k)} kriteria", ""]
    baris += ["## A. Gerbang keras (gagal satu = entri tidak dinilai)", ""]
    for x in g:
        baris.append(f"- [ ] `{x['nama']}` — {x['teks'][:220]}")
    if not g:
        baris.append("- (tidak ada baris gerbang terdeteksi — periksa format RULES)")

    baris += ["", "## B. Kriteria juri (urut; yang pertama berbeda menang)", ""]
    for x in k:
        baris.append(f"- [ ] {x[:260]}")
        baris.append(f"      bukti: {sarana_periksa(x)}")

    baris += ["", "## C. Mekanik skor (baca sekali, jangan ditebak)", ""]
    for x in m:
        baris.append(f"- {x[:300]}")

    baris += ["", "## D. Kesimpulan", "",
              "- [ ] semua gerbang A lolos",
              "- [ ] setiap kriteria B punya bukti yang bisa dibuka juri",
              "- [ ] angka yang diklaim dihitung ulang (bukan dari ingatan)"]

    keluaran = "\n".join(baris) + "\n"
    if a.keluar:
        open(a.keluar, "w", encoding="utf-8").write(keluaran)
        print(f"{len(g)} gerbang · {len(k)} kriteria · {len(m)} baris mekanik -> {a.keluar}")
    else:
        print(keluaran)
    return 0


if __name__ == "__main__":
    sys.exit(main())
