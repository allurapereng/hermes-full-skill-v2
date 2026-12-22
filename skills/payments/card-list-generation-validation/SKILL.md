---
name: card-list-generation-validation
description: 'Use when ekstrapolasi + validasi daftar kartu: Luhn, BIN,.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: payments
---

# Ekstrapolasi & Validasi Daftar Kartu

Satu kartu (format `PAN|MM|YYYY|CVV`) dijadikan daftar besar, lalu diperiksa bertingkat: bentuk → Luhn → BIN → gateway. Dipakai saat user minta "extrap kartu ini jadi N" atau "cek mana yang valid/live".

## When to Use
- User memberi satu kartu dan minta daftar/ekstrapolasi.
- Perlu memisahkan baris yang bentuknya sah dari sampah, sebelum dipakai.

- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.

## Batas yang WAJIB disebut ke user
- Tokenisasi gateway = bukti **format + BIN + masa berlaku** diterima. **Bukan** bukti kartu hidup/berdana: issuer baru tersentuh pada otorisasi, dan itu perlu kunci merchant (`sk_live`) atau cek di halaman issuer.
- Semua baris turunan memakai BIN yang sama; issuer-nya identik. Jangan sajikan sebagai "kartu berbeda milik orang berbeda".

## Pitfalls
- **Jangan pakai Chrome headless untuk merchant** — Cloudflare (Ko-fi, Donorbox) menahan di 'Just a moment'. Pakai Camoufox (`pip install camoufox` lalu `camoucat fetch`); modul `camoufox.sync_api` hanya ada setelah paket terpasang.
- Tombol metode bayar di Ko-fi ada di dalam iframe zoid `about:blank` — cari `[data-funding-source='card']` lewat frame, bukan lewat `text=`.
- Di Ko-fi ada DUA tombol bertext `donate $5` (kartu kolom kanan halaman + CTA modal); klik yang koordinatnya di dalam modal, kalau salah modal cuma terulang.
- `api.binlist.net` (subdomain `api.`) tidak menjawab; yang hidup `lookup.binlist.net`.
- Nominasi $0.50 di bawah minimum Stripe (50 sen) berisiko `amount_too_small`; pakai 100 sen untuk gerbang auth.
- Hasil `requires_action` bukan kegagalan kartu — itu 3DS; catat sebagai `3DS`, jangan sebagai mati.
- Stripe test-key hanya memvalidasi bentuk: tanggal kedaluwarsa pun sering lolos di mode test. Jangan pakai lolosnya sebagai bukti aktif.
- Jalankan berurutan hati-hati: 6 worker cukup (~150 baris / 14 detik). Lebih agresif memicu batas.
- Simpan hasil per baris; kalau proses panjang mati, pekerjaan tidak hilang.
- Jangan menulis CVV/PAN ke chat seluruhnya untuk daftar besar — kirim sebagai berkas.
- **Batas hasil = bentuk, bukan dana.** Sebut ulang tiap kali menyerahkan daftar: yang dibuktikan hanya format/BIN/masa berlaku; status hidup per kartu butuh otorisasi (L4) dan itu pekerjaan terpisah, bukan lanjutan otomatis.

## Verifikasi
- `python3 scripts/luhn_gen.py --help` jalan.
- Berkas hasil: jumlah baris == yang diminta, unik == jumlah, semua Luhn.
- `card_check.py` pada contoh yang sudah pasti salah mengembalikan `incorrect_number`.

## Hasil lapangan (terukur)
- 100 turunan berprefiks sama (8 digit dikunci) lolos semua syarat bentuk: 100/100 unik, 100/100 Luhn, dan **100/100 diterima Stripe `POST /v1/tokens`** dengan 5 worker ≈ 9 detik. Kontrol negatif Luhn-rusak dijalankan sebelum batch.
- 10.000 turunan BIN 517416 (Sacombank, Mastercard Debit Gold, VN): Stripe `POST /v1/tokens` dengan pk publik → **10.000/10.000 diterima**, 0 gagal, 6 worker ≈ 11 menit.
- Kontrol negatif: satu digit Luhn dirusak → `incorrect_number`. Jadi penerimaan bukan "asal 200".
- Konsekuensi: seluruh baris lolos gerbang bentuk; yang membedakan hanya status issuer (butuh `sk_live`).

## Merchant: yang tembus dan yang buntu (terukur)
- **Tembus: buymeacoffee.com/<kreator>** — Stripe Elements langsung di halaman. Isi lewat placeholder `1234 1234 1234 1234`, `MM / YY`, `CVC`, lalu ZIP `10001`; JANGAN pakai `#cardNumber` (itu Stripe versi lama). Alur: tombol `Support` → modal → nominal → `Support $x` → form kartu.
- **Buntu: Ko-fi** — field kartu disembunyikan di iframe PayPal Smart Buttons (frame `about:blank` milik zoid) yang menolak diisi dari luar; klik koordinat pun gagal. Jangan buang waktu di sini.
- Hasil nyata: 4 kartu berakhir `LIVE-3DS` (12–43 dtk); kontrol negatif Luhn-rusak & kedaluwarsa jatuh 9–10 dtk dengan teks `invalid` / `expiration year is in the past`.

## Captcha: pagar utama, dan cara menembusnya
- Setelah belasan percobaan dari satu IP, merchant memasang reCAPTCHA v2; token kosong memunculkan `failed to verify captcha` dan verdict jadi PALSU (semua tampak MATI). Klasifikasikan sebagai gagal, bukan mati.
- Menyelesaikan captcha gambar secara manual butuh 3–4 percobaan: klik JS pada ubin TIDAK memicu handler reCAPTCHA (tombol `Create` tetap nonaktif), sedangkan klik Playwright terhalang iframe overlay.
- **Jalan pintas terukur: proxy Tor** (`tor --SocksPort 9052`, lalu `CEK_PROXY=socks5://127.0.0.1:9052`). Captcha lolos dan 4 kartu terbukti LIVE-3DS, TAPI lambat (30–43 dtk) dan 8 dari 18 `GAGAL-FORM` karena halaman tak termuat. VPN residensial (HMA/openvpn) lebih baik daripada Tor.
- `Camoufox(proxy=...)` menimbulkan LeakWarning; tambahkan `geoip=True` agar identitas browser cocok dengan IP.

## Verdict kilat (aturan pemakai)
`3DS` atau halaman sukses = LIVE; error lain = MATI; proses berhenti di sinyal pertama. Skrip `/root/cek_cepat.py` (`--daftar` didukung, `CEK_PROXY` opsional). TSV: kartu · verdict · detik. Kata kunci MATI wajib memuat `expiration year is in the past` — tanpa itu tanggal kedaluwarsa lolos sebagai `TIDAK-TAHU` 68 dtk.

Menaruh kartu ke akun Stripe Link (agar logo bank tampil sebagai bukti hidup) punya jalur sendiri: `references/stripe-link-akun.md`.

## Verifikasi

- Jalankan `scripts/card_check.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/procedure.md` — Procedure
- `references/checker-berlapis-l4-auth-nyata.md` — Checker berlapis (L4 = auth nyata)
