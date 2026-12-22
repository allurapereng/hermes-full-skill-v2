---
name: judge-calibration
description: 'Use when scoring work like a judge, with honest numbers.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [evaluation, rubric, pairwise, llm-judge, statistics]
triggers:
  - rubrik juri perlu diterjemahkan jadi checklist yang bisa dijalankan
  - harus memilih versi terbaik tanpa menebak
  - klaim "versi baru lebih baik" perlu diaudit dengan angka
dependencies:
  - python3
  - scripts/pairwise.py
  - scripts/rubric_to_checks.py
metadata:
  hermes:
    category: methodology
    tags: [evaluation, rubric, pairwise, llm-judge]
---


# Judge Calibration

Menilai karya dengan cara juri menilai — dan mengaudit penilaian sendiri.
Dua pekerjaan: (1) mengubah rubrik menjadi pemeriksaan yang bisa dijalankan,
(2) membandingkan dua karya secara berpasangan dengan hitungan yang jujur
(win rate + selang), bukan "yang ini lebih bagus".

## When to use

- Ada RULES/kit yang memuat kriteria juri dan perlu diterjemahkan jadi checklist.
- Perlu memutuskan versi mana yang dikirim (`v7` atau `v9`) tanpa menebak.
- Perlu mengaudit klaim "versi baru lebih baik" — termasuk milik sendiri.
- Skor/juri memberi angka dan kita harus melaporkannya ke bos ku tanpa melebihkan.

- **Bukan untuk:** menilai karya tanpa rubrik/kriteria yang bisa diekstrak, memilih
  pemenang lomba berdasarkan selera, atau menggantikan QA teknis (test, review).

## 5. Kalibrasi terhadap hasil nyata

- Skor dev dan skor final beda: v9 0,977117 (SE 0,005167) vs v7 0,981660
  (SE 0,004436) → selisih −0,45 pp, **di dalam satu SE**; final tetap v7.
- Dua sumber skor untuk entri yang sama bisa berbeda sampai ~0,7 poin
  (owner view vs daftar publik) — **jangan dicampur**.
- Skor di daftar publik = mikro/1.000.000 (982.336 = 98,2336%); rank = 1 + jumlah
  skor lebih tinggi; kalau metriknya waktu (diff-speed, `cpu_us`) **kecil lebih
  baik** — arah metrik wajib dicek sebelum menyimpulkan "rank turun".
- Contoh arah yang salah baca: "juara 917" pada papan diff-speed = 9,17 detik
  (lambat), bukan 91,7%.

## 6. Gerbang kejujuran

- [ ] Setiap angka persentase disertai **n** dan **selang** (atau SE).
- [ ] Selisih < 1 SE tidak disebut perbaikan/kerusakan; disebut "tidak berbeda".
- [ ] Tidak pernah membulatkan ke atas demi terlihat lebih baik (97,96 → "98").
- [ ] Perbandingan selalu menyebut **apa yang dibandingkan** (versi, commit, tanggal).
- [ ] Bias posisi dilaporkan bila memakai juri model.
- [ ] Kalau kalah, ditulis kalah; kalau menang tipis, ditulis "tipis".

## Langkah kerja

1. `rubric_to_checks.py` → checklist A/B/C.
2. Pastikan semua gerbang A lolos **sebelum** membandingkan (karya tidak valid
   tidak perlu dinilai).
3. Pilih dua kandidat; jalankan `pairwise.py --n 10..14` dengan juri yang sama
   yang akan menilai nanti (model + prompt sama).
4. Baca: win rate, selang, bias posisi, skor rata-rata.
5. Bila selang memuat 0,5 → jangan ganti versi; simpan yang sekarang.
6. Laporkan angka + n + selang + keputusan.

## 8. Jebakan (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| "Versi baru 70% lebih baik" untuk dua versi mirip | bias posisi juri | acak urutan, laporkan bias, pakai selang |
| Juri memilih yang lebih panjang selalu | prompt tidak menyebut kriteria | suntikkan kriteria urut dari RULES |
| Skor naik tapi rank turun | dua sumber skor dicampur | pakai satu sumber (owner view) untuk keputusan |
| Rank "membaik" padahal lebih lambat | metrik terbalik (cpu_us) | cek arah metrik dulu |
| Kesimpulan berubah tiap kali diuji | n terlalu kecil (< 6) | naikkan n, jangan menambah kriteria |
| Kriteria "terasa" beda dengan RULES | rubrik dari ingatan | ekstrak ulang dengan `rubric_to_checks.py` |
| Menang di dev, kalah di final | overfit ke satu artefak | uji dengan artefak persis yang dikirim (kontak sheet) |

## Perintah

```bash
S=~/.hermes/skills/methodology/judge-calibration/scripts
python3 $S/rubric_to_checks.py ~/makefun/kit-xxx --keluar checklist.md
python3 $S/pairwise.py --a v7.png --b v9.png --n 12 --juri 'python3 juri.py' --json
python3 $S/pairwise.py --a a.txt --b b.txt --n 6 --kering     # cek jadwal dulu
python3 $S/pairwise.py --a x --b x --n 10 --juri 'python3 juri.py'   # uji bias juri
```

## Referensi

- `references/rubric-and-bias.md` — mekanik juri make.fun (dua panggilan, margin,
  1.536 token), sumber bias yang terukur, dan cara menulis prompt juri tiruan.
- `references/calibration-log.md` — catatan kalibrasi: skor per versi, n, SE,
  dan keputusan yang diambil (termasuk yang terbukti salah).
- `makefun-rules-gate` — mengubah RULES menjadi gerbang teknis sebelum dinilai.
- `visual-byte-craft` — menyiapkan artefak gambar agar terbaca di ukuran juri.


## Edge case

- **n kecil (< 6):** hasil berubah-ubah; jangan menyimpulkan apa pun sampai n naik.
- **Juri model berubah versi di tengah run:** semua pasangan harus dinilai juri
  yang sama; kalau tidak, pisahkan run dan jangan campur angkanya.
- **Artefak tidak setara** (resolusi/panjang beda): samakan dulu format yang dinilai;
  kalau tidak, juri menilai ukuran file, bukan kualitas.
- **Skor eksternal (leaderboard) vs skor sendiri:** jangan dibandingkan langsung;
  metrik dan normalisasinya bisa berbeda.
- **Seri:** laporkan sebagai seri, jangan dipaksa jadi menang/kalah.
- **Bias posisi:** selalu uji dengan menukar A/B; selisih besar antar-urutan berarti
  hasil tidak bisa dipercaya.

## Sumber

- https://arxiv.org/html/2406.07791v8 (position bias LLM-as-a-judge)
- https://aclanthology.org/2025.coling-demos.6.pdf (Evalica: leaderboard + CI)
- https://github.com/leo-statai/llm-eval-stats (selang keyakinan evaluasi LLM)

## Verifikasi

- Jalankan `scripts/pairwise.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan lanjutan

- `references/mekanik-skor-make-fun-terukur-dari-resolutio.md`
- `references/3-protokol-perbandingan-berpasangan.md`
- `references/1-ambil-rubrik-dari-sumbernya-jangan-dari-in.md`
- `references/2-mekanik-juri-yang-mengubah-strategi.md`
- `references/4-apa-yang-benar-benar-menggerakkan-juri-ang.md`
