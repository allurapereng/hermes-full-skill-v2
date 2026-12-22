---
name: makefun-no-regression
description: "Use when re-entering a make.fun bounty without regressing."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
tags: [makefun, anti-regresi, baseline, skor, gerbang]
triggers:
  - "entry ulang bounty make.fun"
  - "jangan sampai skor turun"
  - "bandingkan skor dengan baseline"
dependencies: [python3]
---

# make.fun — Anti-Regresi

Hukum kausal dari 16 entri nyata: entri baru harus dibuktikan **tidak lebih buruk** sebelum
dirender. Angka dulu, selera belakangan.

## When to use

- Akan entry ulang bounty make.fun yang sudah punya skor (punyamu atau milik orang lain).
- Punya ide "menambah sesuatu biar lebih bagus" dan perlu tahu apakah itu naik atau turun.
- Sudah tahu skor top-1 dan ingin memastikan entri baru tidak lebih buruk.

Bukan untuk: bounty baru tanpa baseline (`makefun-game-dna` / `makefun-site-dna`), atau mekanika
fee/kuota (`makefun-rules-gate`).

## Langkah kerja

1. **Hukum 0 — prediksi tertulis sebelum render**: `naik / netral / turun` + satu kalimat mekanisme.
   Tanpa prediksi, entri tidak boleh dirender.
2. **Hukum 2 — baseline ganda**: `B` = skor terbaik kita di bounty itu (bukan rata-rata, bukan
   versi terakhir); `T` = top-1 yang terlihat. Syarat submit: prediksi > B **dan** tidak ada alasan
   struktural kenapa < B. Kalau tidak, simpan sebagai eksperimen lab (render lokal, tanpa kuota).
3. **Jangan campur dua sumber angka**: owner view (`/api/submissions/<id>`) untuk memilih final pick;
   daftar publik (paginasi `/competitions/<slug>/submissions`, 100/halaman) untuk menghitung rank.
   Selisih keduanya bisa ~0,7 poin. Kuota dihitung per bounty, bukan per akun.
4. **Hukum 3 — satu variabel, bukti piksel**: selain elemen yang diubah, halaman harus byte-identik.
   Diff piksel harus berada di dalam bbox elemen yang diubah; piksel berubah di luar bbox = mengubah
   lebih dari satu hal → tolak.
5. **Hukum 4 — metrik visual bukan penentu**: warna/kontras/jumlah baris hanya detektor cacat.
   Penilaian datang dari skor server + adu head-to-head.
6. **Jalankan gerbang**: `gerbang.py --hipotesis h.json --baseline <B>` harus mencetak LULUS.
7. **Hukum 5 — kunci final**: entri terbaik = `makefun final <slug> <submission_id>`; submit baru
   tidak otomatis mengganti final pick. Kalau skor baru turun, kembalikan final ke terbaik dan catat
   penyebabnya tanpa membela diri.
8. **Catat** hasil (skor, tanggal, apa yang diubah, hipotesis benar/salah) untuk pelajaran berikutnya.

## Contoh

```bash
# gerbang anti-regresi (baca hipotesis + baseline, cetak LULUS/TOLAK)
python3 ~/.hermes/skills/business/makefun-no-regression/scripts/gerbang.py \
  --hipotesis hipotesis.json --baseline 98.1660

# kunci entri terbaik
node cli/makefun.mjs final <slug> <submission_id>

# hitung rank sendiri (leaderboard menyembunyikan metrik)
python3 /root/makefun/hitung_rank.py <slug>

# diff piksel: pastikan hanya area yang diubah berbeda
python3 - <<'PY'
from PIL import Image, ImageChops
a,b=Image.open("lama.png"),Image.open("baru.png")
ImageChops.difference(a.convert("RGB"),b.convert("RGB")).getbbox()  # harus <= bbox elemen
PY
```

## Edge case

- **Skor turun tanpa perubahan visual**: bisa noise penilaian juri; ulangi 1× dan bandingkan, jangan
  langsung menyimpulkan. Kalau tetap turun, rollback ke versi terbaik.
- **Dua variabel berubah bersamaan**: tidak bisa diatribusikan — pisah jadi dua eksperimen.
- **Leaderboard disembunyikan**: pakai endpoint publik + hitung rank sendiri; jangan menebak.
- **Final pick terkunci**: masih bisa diganti sampai deadline tanpa `--keypair`, tapi jangan
  bergantung pada itu; kunci setelah LULUS.
- **Kuota habis**: jangan submit; simpan di lab dan tunggu kuota bounty berikutnya.
- **Prediksi benar tapi skor turun**: catat sebagai model yang salah; jangan mengulang alasan sama.

## Guardrail

- Jangan submit entri dengan prediksi ≤ B.
- Jangan submit tanpa hipotesis tertulis; jangan mengubah lebih dari satu variabel.
- Jangan memilih final pick berdasarkan selera; pakai skor dan adu nyata.
- Jangan mengklaim "lebih baik" tanpa angka dari sumber yang sama.

## Kriteria selesai

- [ ] Prediksi tertulis ada sebelum render.
- [ ] Baseline B dan T tercatat dari sumber yang benar.
- [ ] Diff piksel membuktikan satu variabel (bbox cocok).
- [ ] Gerbang mencetak LULUS; final pick terkunci ke entri terbaik.
- [ ] Hasil dan pelajaran dicatat.

## Sumber

- https://inkandsignal.co/testing-one-variable-at-a-time/ — prinsip mengubah satu elemen per perbandingan.
- https://github.com/Laaaaksh/diffboard — visual regression: diff piksel, review seperti PR.
- https://docs.opengame.io/guides/leaderboards — leaderboard menyimpan skor terbaik per pemain; relevansi untuk memilih entri final.

## Referensi

- `references/tangga-skor.md`, `references/palet-juara-98.md`, `references/dua-versi-rollback.md`
- `references/hukum-1-kelas-perubahan-bukan-selera-data-16.md`, `references/prosedur-9-langkah-wajib-berurutan.md`
- `references/hukum-5b-dua-versi-sekali-jalan-rollback-oto.md`, `references/pitfalls-gejala-obat.md`
- `scripts/gerbang.py`, `scripts/pantau_skor.py`
