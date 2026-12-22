#!/usr/bin/env python3
"""uji_deteksi.py — kalibrasi skor deteksi AUTO-PROMPTFORGE (bagian B).

Aturan skor (lihat auto/bootstrap.md):
  +2  panjang <= 3 kalimat
  +2  tanpa penomoran/fase/gate
  +2  memuat >=2 URL atau >=3 topik berbeda
  +1  mengandung typo atau campur bahasa
  +2  memakai kata: buatkan, suruh, perintah, prompt, promter, skrip untuk agent
  -3  memakai penanda suppress: "langsung", "jangan dikompilasi", "eksekusi saja", "sudah jelas"
  -3  sudah bertanda [pf]

Ambang: skor >= 5 COMPILE · 3-4 POLISH · <= 2 PASS-THROUGH.

Implementasi topik: token konten unik (>=3 huruf), huruf kecil, setelah URL,
stopword, dan frasa suppress dibuang. Ini yang membuat "cari marketplace yang bayar"
mencapai 3 topik (cari, marketplace, bayar) sehingga COMPILE pada ambang 5,
sesuai catatan kalibrasi bagian D ("jika tidak terkompilasi -> ambang 5->4"),
tetapi ambang tabel tidak diubah.
"""
import re
import sys

COMPILE_MIN = 5
POLISH_MIN = 3

URL_RE = re.compile(r"https?://\S+", re.I)
KATA_KUNCI = ["buatkan", "suruh", "perintah", "prompt", "promter", "skrip untuk agent"]
PENANDA_SUPPRESS = ["langsung", "jangan dikompilasi", "eksekusi saja", "sudah jelas"]
FASE_RE = re.compile(r"(?i)\b(fase|phase|gate|tahap|step|langkah)\b|\bg[0-8]\b")
PENOMORAN_RE = re.compile(r"(?m)^\s*(?:\d+[.)]|[-*])\s+")
KALIMAT_RE = re.compile(r"[.!?]+")
STOPWORD = set("""yang di ke dan atau untuk dengan dari pada ini itu saat agar supaya biar
saya aku kamu kita kami mereka sebuah satu dua para si sang oleh dalam atas bawah
the a an of to for and or with in on at by from is are be it this that do does please
ada adalah akan bisa dapat harus juga lebih sudah telah tidak bukan""".split())
# Campur bahasa: kata fungsi/verba Inggris umum. Typo/slang: daftar kecil kata non-baku.
CAMPUR_EN = set("""build create make check find search scan list show get set run fix
write read update delete add remove test verify report execute compile polish
please using need want must should""".split())
SLANG_TYPO = set("""nyisir gmn gimana aja dong sih ngga gak udah bgt dll trs tp
bikin cariin tlg tlong mksh makasih""".split())


def hitung_skor(teks: str):
    t = teks.strip()
    rincian = []

    tanpa_url = URL_RE.sub(" ", t)
    kalimat = [s for s in KALIMAT_RE.split(tanpa_url) if s.strip()]
    n_kalimat = len(kalimat) or 1
    if n_kalimat <= 3:
        rincian.append((2, f"panjang {n_kalimat} kalimat <=3"))
    else:
        rincian.append((0, f"panjang {n_kalimat} kalimat >3"))

    ada_fase = bool(FASE_RE.search(t)) or bool(PENOMORAN_RE.search(t))
    if not ada_fase:
        rincian.append((2, "tanpa penomoran/fase/gate"))
    else:
        rincian.append((0, "ada penomoran/fase/gate"))

    n_url = len(URL_RE.findall(t))
    bersih = URL_RE.sub(" ", t).lower()
    for frasa in PENANDA_SUPPRESS:
        bersih = re.sub(r"\b" + re.escape(frasa) + r"\b", " ", bersih)
    token = [w for w in re.findall(r"[a-z]+", bersih) if len(w) >= 3 and w not in STOPWORD]
    topik = sorted(set(token))
    if n_url >= 2 or len(topik) >= 3:
        rincian.append((2, f"url={n_url} topik={len(topik)} {topik}"))
    else:
        rincian.append((0, f"url={n_url} topik={len(topik)} {topik}"))

    kata = set(re.findall(r"[a-z]+", t.lower()))
    typo = sorted(kata & (CAMPUR_EN | SLANG_TYPO))
    if typo:
        rincian.append((1, f"typo/campur bahasa: {', '.join(typo)}"))
    else:
        rincian.append((0, "typo/campur bahasa: -"))

    kunci = [k for k in KATA_KUNCI if re.search(r"\b" + re.escape(k) + r"\b", t.lower())]
    if kunci:
        rincian.append((2, f"kata kunci: {', '.join(kunci)}"))
    else:
        rincian.append((0, "kata kunci: -"))

    supp = [p for p in PENANDA_SUPPRESS if p in t.lower()]
    if supp:
        rincian.append((-3, f"penanda suppress: {', '.join(supp)}"))
    if re.search(r"\[\s*pf\s*\]", t, re.I):
        rincian.append((-3, "sudah bertanda [pf]"))

    skor = sum(n for n, _ in rincian)
    if skor >= COMPILE_MIN:
        hasil = "COMPILE"
    elif skor >= POLISH_MIN:
        hasil = "POLISH"
    else:
        hasil = "PASS-THROUGH"
    return skor, hasil, rincian


KASUS = [
    ("cari marketplace yang bayar", "COMPILE"),
    ("buatkan prompt untuk nyisir api", "COMPILE"),
    ("https://a.com https://b.com cari celah", "COMPILE"),
    ("[pf] jalankan fase 2", "PASS-THROUGH"),
    ("langsung eksekusi saja", "PASS-THROUGH"),
]


def main():
    gagal = 0
    print(f"{'#':<2} {'input':<42} {'skor':>4}  {'hasil':<13} {'harus':<13} status")
    print("-" * 96)
    for i, (teks, harus) in enumerate(KASUS, 1):
        skor, hasil, rincian = hitung_skor(teks)
        ok = hasil == harus
        if not ok:
            gagal += 1
        print(f"{i:<2} {teks:<42} {skor:>4}  {hasil:<13} {harus:<13} {'OK' if ok else 'GAGAL'}")
        for n, alasan in rincian:
            print(f"      {n:+d}  {alasan}")
    print("-" * 96)
    print(f"  {len(KASUS) - gagal}/{len(KASUS)} kasus sesuai tabel D.")
    if gagal:
        print("  GERBANG GAGAL: sesuaikan implementasi skor, jangan tabelnya.")
        return 1
    print("  GERBANG LULUS: kelima kasus persis seperti tabel D.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
