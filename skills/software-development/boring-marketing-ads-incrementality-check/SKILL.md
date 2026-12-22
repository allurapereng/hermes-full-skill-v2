---
name: boring-marketing-ads-incrementality-check
description: 'Use when designing a matched ad pause test.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Boring marketing ads incrementality check

## When to use

- Klien/owner bertanya "iklan ini benar-benar menambah telepon, atau cuma mengklaim konversi?" dan perlu bukti dari pause-test satu kampanye.
- Data iklan menunjukkan konversi platform naik, sementara job/penjualan yang tercatat datar — perlu uji inkrementalitas dengan log telepon.
- Owner mau memutuskan lanjut/jeda kampanye atau menaikkan budget dan butuh angka biaya per telepon nyata sebelum memutuskan.
- Bukan untuk: audit metrik iklan tanpa log telepon, atau menghitung ROI multi-channel yang butuh atribusi lain (pakai `analytics` / riset pasar).

## Alur kerja

1. Tulis konteks sebelum menyentuh data: satu baris `## INCREMENTALITY CHECK: <campaign>` plus tanggal dan tujuan cek.
2. Tetapkan definisi metrik yang dipakai (jangan pakai konversi platform sebagai bukti):
   - **Inbound calls, raw** — kasar, belum disaring; berisi spam, salah sambung, dan telepon soal job berjalan.
   - **Answered inbound calls 30 detik atau lebih, di jalur publik** — buang staff, vendor, dan nomor spam yang dikenal.
   - **Unique callers** — satu pelanggan menelepon lima kali tetap satu pemanggil.
   - **Google Business Profile call clicks**, dari Performance view per hari (hanya pemres banding, bukan bukti utama).
3. Susun rencana tertulis **sebelum** pause: kampanye, spend, klaim platform per hari, jendela waktu, dan aturan keputusan. Contoh: "Jika answered 30-second calls per hari turun di bawah X, kampanye tidak membawa telepon."
4. Pilih satu kampanye yang dicurigai; pause hanya itu, sisanya tetap. Jangan ubah budget/kreatif di jendela berjalan.
5. Tentukan jendela: minggu utuh, minimal 2 minggu before + 2 minggu during, 4 bila owner sanggup; before dan after harus menutup fluktuasi normal.
6. Ekspor log telepon ke CSV, lalu jalankan `scripts/call_log.py pause-test` dengan `--before`, `--during`, `--after`, filter `--line`, `--exclude`, dan `--utc-offset`.
7. Baca laporan markdown: rata-rata weekday dan weekend dipisah, rentang normal dari before window, lalu bandingkan during.
8. Hitung pembanding: (a) normal swing dari rentang mingguan before; (b) data tahun lalu bila log mencapai satu tahun; (c) volume rendah (<5 telepon nyata/hari) — penurunan 20% tenggelam dalam noise, nyatakan tidak konklusif.
9. Tulis readout: tabel before/during/after, deduction, dan recheck date; seatkan keputusan di baris pertama setelah readout ada.

## Perintah kunci

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/call_log.py pause-test calls.csv \
  --before 2026-03-02:2026-03-29 --during 2026-03-30:2026-04-26 \
  --after 2026-04-27:2026-05-24 --line "Main" --exclude staff-numbers.txt --utc-offset -6
```

```bash
# kolom tidak terdeteksi otomatis? paksa lewat override
python3 ${CLAUDE_SKILL_DIR}/scripts/call_log.py pause-test calls.csv \
  --before 2026-03-02:2026-03-29 --during 2026-03-30:2026-04-26 \
  --time-col createdAt --duration-col duration --status-col status \
  --min-seconds 30 --utc-offset -6

# ringkasan miss-call & kecepatan balas (dipakai /speed-to-lead)
python3 ${CLAUDE_SKILL_DIR}/scripts/call_log.py summary calls.csv \
  --hours "Mon-Fri 07:00-18:00,Sat 08:00-12:00" --out never-called-back.csv
```

Skrip hanya standar library; menulis berkas hanya jika `--out` diberikan (berisi nomor pelanggan — simpan lokal, jangan commit).

## Jebakan

- **Platform conversions adalah klaim, bukan bukti.** Bukti datang dari log telepon, bukan dashboard iklan.
- **Tidak ada vonis yang data tidak sanggup bawa.** Jendela pendek, perubahan bertumpuk (ganti kreatif/harga/budget), atau volume rendah → tulis "tidak konklusif".
- **Pause adalah keputusan owner.** Rencanakan dan tunjukkan biayanya; jangan pause sendiri.
- **Jangan menilai dengan call classifier otomatis** sebelum cek cakupannya; classifier bisa salah menghitung telepon nyata.
- **Timing:** hindari libur, pergantian musim (heat wave pertama untuk HVAC), dan minggu dengan event lokal besar.
- **Expect status calls:** sebagian besar telepon bisa soal job yang sudah berjalan (waktu datang, invoice, sparepart) — saring dari metrik "brings calls".
- **Branded search, retargeting, atau hasil Meta** yang menyentuh orang yang sudah berniat beli bukan uji inkremental yang bersih.
- **Filter to public lines + inbound**; drop staff/vendor/spam. Satu nomor staff yang lolos bisa menggeser rata-rata harian.
- Selalu pakai `100%`/tanggal utuh; jangan memotong jendela untuk "membuang outlier" setelah melihat hasil.

## Verifikasi

- Jalankan `scripts/call_log.py pause-test` pada satu CSV contoh; cek exit code 0 dan tabel before/during/after tercetak.
- Cek mode inferensi kolom: baris "column names guessed" harus cocok dengan header CSV; jika tidak, pakai `--*-col`.
- Jalankan ulang perintah 2×; angka harus identik.
- Uji satu kasus salah (CSV tanpa kolom durasi, atau `--line` yang tak ada) — harus gagal jelas atau melaporkan 0, bukan angka karangan.

## Sumber

- https://www.thinkwithgoogle.com/marketing-strategies/data-and-measurement/incrementality-testing/
- https://support.google.com/google-ads/answer/1722022
- https://otexts.com/fpp3/
