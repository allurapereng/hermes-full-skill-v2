#!/usr/bin/env python3
"""Gerbang anti-regresi entri ulang make.fun.

Menilai SATU hipotesis perubahan sebelum render. Menolak kelas perubahan yang
terbukti menurunkan skor pada data kami, menolak prediksi yang tidak lebih tinggi
dari baseline, dan menolak hipotesis tanpa mekanisme/bbox.

Pemakaian:
  python3 gerbang.py --hipotesis h.json --baseline 98.1660
  python3 gerbang.py --contoh > h.json        # template hipotesis
  python3 gerbang.py --kelas                  # tabel kelas perubahan

Format h.json:
{
  "kelas": "tulis_ulang_elemen",
  "elemen": "bar region di bawah hero",
  "prediksi": "naik",
  "mekanisme": "jumlah region 8+7+4+4+3+3 bisa dijumlah pembaca menjadi 29 = angka di kepala halaman",
  "bbox": [27, 149, 996, 160],
  "prediksi_skor": 98.30,
  "baseline": 98.1660,
  "top1": 98.69
}

Exit 0 = LULUS (boleh render), 1 = TOLAK, 2 = argumen salah.
"""
import argparse
import json
import sys

# Delta terukur pada entri nyata (news-image 26-29 Nov 2026).
KELAS = {
    "tulis_ulang_elemen": (True, "+0.33 / +0.13", "menulis ulang elemen yang sudah ada dengan informasi yang saling mengunci"),
    "tambah_blok": (False, "-0.58", "menambah blok/ornamen baru"),
    "tambah_baris": (False, "-0.05", "menambah baris teks kecil"),
    "tukar_gambar": (False, "-1.41", "menukar ilustrasi/hero"),
    "ganti_cerita": (False, "-0.87", "mengganti cerita/gambar yang sudah ada"),
    "kecilkan_huruf": (False, "-3.69", "mengecilkan huruf footer/tanggal"),
    "kurangi_cerita": (False, "-1.16", "mengurangi jumlah cerita demi 'lebih mudah dibaca'"),
    "perbesar_huruf": (None, "+-0.00", "memperbesar huruf tanpa mengubah struktur (netral)"),
    "ubah_komposisi": (False, "-2.79 / -1.23", "mengubah komposisi kartu (besar & sedikit)"),
}

MIN_MEKANISME = 25  # karakter


def tolak(alasan):
    print(f"TOLAK — {alasan}")
    return 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--hipotesis")
    p.add_argument("--baseline", type=float)
    p.add_argument("--contoh", action="store_true")
    p.add_argument("--kelas", action="store_true")
    a = p.parse_args()

    if a.kelas:
        print(f"{'kelas':22} {'izin':6} {'delta terukur':14} keterangan")
        for k, (ok, delta, ket) in KELAS.items():
            izin = "BOLEH" if ok is True else ("NETRAL" if ok is None else "TOLAK")
            print(f"{k:22} {izin:6} {delta:14} {ket}")
        return 0

    if a.contoh:
        print(json.dumps({
            "kelas": "tulis_ulang_elemen",
            "elemen": "bar region di bawah hero",
            "prediksi": "naik",
            "mekanisme": "jumlah region 8+7+4+4+3+3 bisa dijumlah pembaca menjadi 29 = angka di kepala halaman",
            "bbox": [27, 149, 996, 160],
            "prediksi_skor": 98.30,
            "baseline": 98.1660,
            "top1": 98.69,
        }, indent=2, ensure_ascii=False))
        return 0

    if not a.hipotesis:
        print(__doc__)
        return 2

    try:
        h = json.load(open(a.hipotesis))
    except Exception as e:
        print(f"TOLAK — hipotesis tidak terbaca: {e}")
        return 2

    kelas = h.get("kelas", "")
    if kelas not in KELAS:
        return tolak(f"kelas '{kelas}' tidak dikenal. Pilih salah satu: {', '.join(KELAS)}")

    ok, delta, ket = KELAS[kelas]
    if ok is False:
        return tolak(f"kelas '{kelas}' TERBUKTI menurunkan skor ({delta}) — {ket}. "
                     f"Yang boleh hanya 'tulis_ulang_elemen'.")

    pred = (h.get("prediksi") or "").lower()
    if pred != "naik":
        return tolak(f"prediksi '{pred or '(kosong)'}' — entri ulang hanya boleh dikirim bila diprediksi NAIK.")

    mek = (h.get("mekanisme") or "").strip()
    if len(mek) < MIN_MEKANISME:
        return tolak(f"mekanisme terlalu pendek ({len(mek)} char < {MIN_MEKANISME}). "
                     f"Tulis APA yang membuat juri membaca halaman berbeda, bukan 'biar bagus'.")

    baseline = a.baseline if a.baseline is not None else h.get("baseline")
    if baseline is None:
        return tolak("baseline tidak diberikan (--baseline atau field 'baseline'). Tanpa baseline, tidak ada pembanding.")
    try:
        baseline = float(baseline)
    except (TypeError, ValueError):
        return tolak("baseline bukan angka.")

    target = h.get("prediksi_skor")
    if target is None:
        return tolak("prediksi_skor wajib diisi — angka, bukan perasaan.")
    try:
        target = float(target)
    except (TypeError, ValueError):
        return tolak("prediksi_skor bukan angka.")
    if target <= baseline:
        return tolak(f"prediksi skor {target:.4f} ≤ baseline {baseline:.4f} — tidak ada alasan memakai kuota.")

    if not h.get("bbox"):
        return tolak("bbox elemen yang diubah wajib diisi — tanpa itu tidak bisa dibuktikan hanya satu hal yang berubah.")

    top1 = h.get("top1")
    print("LULUS — hipotesis boleh dirender.")
    print(f"  kelas      : {kelas} (delta historis {delta})")
    print(f"  elemen     : {h.get('elemen', '-')}")
    print(f"  bbox       : {h['bbox']}  ← diff piksel HARUS berada di dalam kotak ini")
    print(f"  prediksi   : {target:.4f} vs baseline {baseline:.4f} (+{target - baseline:.4f})")
    if top1:
        print(f"  top-1      : {top1} → jarak {float(top1) - target:+.4f}")
    print("  langkah    : render → diff piksel (luar bbox harus 0) → gate bentuk → submit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
