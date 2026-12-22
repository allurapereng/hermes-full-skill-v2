---
name: ladang-uang-tanpa-modal
description: "Use when screening zero-capital earning sites for worth."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
tags: [penghasilan, indonesia, payout, scam-screen, katalog]
triggers:
  - "cari ladang uang tanpa modal"
  - "web yang bisa menghasilkan"
  - "kerja online tanpa modal"
dependencies: [curl, python3]
---

# Ladang Uang Tanpa Modal

Katalog + prosedur mencari, memverifikasi, dan menyaring platform penghasilan internet tanpa
modal awal (bayaran bank, PayPal, atau kripto) untuk operator Indonesia.

## When to use

- Operator minta "cari ladang uang", "web yang bisa menghasilkan", "kerja online tanpa modal".
- Mau menambah sumber pendapatan baru selain yang sudah dipakai (make.fun, taskmarket, ugig).
- Muncul platform baru di feed agregat / Threads / daftar "repo killer" — verifikasi dulu sebelum dipakai.

Bukan untuk: platform yang menilai/merekrut manusia dengan identitas karyawan (→ `money-farm`),
atau riset ide bisnis (→ `ai-income-lab`), atau bounty keamanan (→ `bug-bounty`).

## Prosedur

1. **Kumpulkan dari banyak sumber paralel.** Kategori: bank/PayPal · kripto · freelance+AI-training ·
   finansial/referral/survei · konten & bounty dokumen · penyaring penipuan. Sebar ke 5–6 subagent,
   satu kategori satu anak; masing-masing menulis JSON + MD.
2. **Verifikasi HTTP nyata per situs** (`curl -s -o /dev/null -w '%{http_code}' -A 'Mozilla/5.0…' <url>`).
   403 Cloudflare = "perlu browser/HP", bukan mati. 000/NX = catat mati atau cari domain benar.
3. **Tiap entri wajib 11 kolom**: nama · URL · http · cara dapat uang (langkah) · bayar via ·
   payout min · syarat Indonesia · estimasi (dengan sumber angka) · blocker · modal (0/tidak) ·
   verdict SAH/ABU/TOLAK.
4. **Saring** dengan checklist 12 titik. Entri tanpa URL atau tanpa cara → dibuang.
5. **Gabungkan**: `python3 /root/ladang-dana/gabung.py` → `/root/ladang-dana/LADANG-KATALOG.md`.
6. **Lapor ringkas**: jumlah entri, top-5 per kategori (nama · bayar via · minimum · estimasi),
   daftar gagal verifikasi. Operator yang memilih; jangan memilih untuk dia.

## Gerbang 12 titik

0 poin merah = SAH · 1–2 = ABU (jangan pakai uang sendiri) · ≥3 = TOLAK.

1. Minta deposit/top-up untuk unlock misi atau penarikan.
2. Rekrut & instruksi lewat WhatsApp/Telegram pribadi, bukan platform resmi.
3. Untung tidak realistis (return tetap, "pasti profit").
4. Tidak ada entitas perusahaan / alamat / ToS.
5. Bayaran hanya dari merekrut orang (referral berjenjang).
6. Tidak ada bukti bayar publik sedari dulu.
7. Domain baru (<6 bulan) tanpa jejak arsip.
8. Pembayaran hanya kripto ke alamat pribadi tanpa escrow.
9. Tidak menerima Indonesia padahal diklaim bisa.
10. Butuh data pribadi berlebihan (KTP + selfie + kartu) sebelum ada pekerjaan.
11. ToS memuat "no guaranteed earnings" tetapi iklan menjanjikan angka pasti.
12. Ulasan hanya positif seragam / akun baru.

Pemetaan ke skor eksternal: 7-point scorecard (0–2 per poin: tanpa bayar di muka, aturan payout
jelas, perusahaan nyata, bukti independen konsisten, dukungan nyata, syarat transparan, keluhan
publik) — skor rendah = TOLAK. Red flag tambahan yang terdokumentasi: gaji "terlalu bagus",
biaya peralatan/pelatihan di muka, cek yang harus di-deposit-kan, wawancara hanya via chat,
rekrutmen instan tanpa seleksi, minta rekening pribadi untuk transfer.

## Perintah teruji

```bash
# verifikasi HTTP nyata satu situs
curl -s -o /dev/null -m 12 -w '%{http_code}\n' -A 'Mozilla/5.0 (X11; Linux x86_64)' https://prolific.com

# gabungkan semua katalog jadi satu tabel untuk operator
python3 /root/ladang-dana/gabung.py

# alur akses ber-IP/rotasi proxy (uji, tembus, jaga, skor)
python3 /root/ladang/akun/bypass.py uji
python3 /root/ladang/akun/bypass.py tembus <url>
python3 /root/ladang/akun/bypass.py skor
# PM2 `bypass-jaga` = health-check 300 dtk; berkas: proxy-hidup.json · proxy-penang.txt · proxy-riwayat.json

# kirim ringkasan ke Telegram operator (opsional)
python3 /root/ladang-dana/gabung.py --kirim
```

## Edge case

- **403 tapi situs asli**: uji dengan browser/HP; jangan langsung vonis mati.
- **Bayar via GoPay/OVO/DANA**: catat apakah payout lokal atau butuh rekening luar; ini syarat Indonesia.
- **Payout minimum tinggi**: tulis angkanya; jangan bulatkan "kecil".
- **Platform baru tanpa jejak**: masukkan ABU, bukan SAH, walaupun tampak profesional.
- **Estimasi tanpa sumber**: tulis rentang + tanda "belum terverifikasi"; jangan sajikan sebagai fakta.
- **Situs mati setelah dikatalogkan**: tandai tanggal cek terakhir dan verdict ulang saat dicek lagi.

## Guardrail

- Jangan pernah menyarankan deposit, top-up, atau "upgrade akun" sebagai syarat kerja.
- Jangan memakai akun/identitas orang lain untuk mendaftar.
- Jangan mengarang estimasi penghasilan; setiap angka butuh sumber.
- Jangan memilihkan platform untuk operator — sajikan tabel dan verdict.

## Kriteria selesai

- [ ] Setiap entri punya 11 kolom dan URL yang benar-benar dicek (kode HTTP tercatat).
- [ ] Setiap entri lolos/tertolak lewat gerbang 12 titik dengan alasan tertulis.
- [ ] Katalog tergabung dan jumlah entri lengkap dilaporkan.
- [ ] Entri gagal verifikasi didaftar terpisah, bukan dibuang diam-diam.

## Sumber

- https://extension.usu.edu/remoteworkcertificate/job-search-resource-hub/articles/12-remote-job-scam-red-flags — 12 red flag kerja remote.
- https://www.mybreadmoney.com/legit-or-scam-scorecard-for-money-making-sites/ — scorecard 7 poin untuk situs penghasil uang.
- https://aitrainingindex.com/countries/indonesia — platform AI-training yang menerima pekerja Indonesia (Outlier, Mercor, Mindrift, Prolific).

## Referensi

- `references/katalog-2026-12.md`, `references/akses-ip-dan-proxy.md`, `references/pitfall-gejala-obat.md`, `references/giftcard-us-2026-12.md`
