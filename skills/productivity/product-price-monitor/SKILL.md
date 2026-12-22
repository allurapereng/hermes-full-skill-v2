---
name: product-price-monitor
description: "Use when watching a price or stock and alerting on change."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
tags: [price-watch, monitoring, alerts, cron, ecommerce]
triggers:
  - "alert me when this price drops"
  - "watch this flight price"
  - "track this item's stock"
dependencies: [python3, curl]
---

# Product Price Monitor

Memantau satu barang/penawaran konkret dan memberi alert saat harga total atau ketersediaan
melewati syarat. Setup sekali di foreground; pemeriksaan berkala lewat `cronjob`.

## When to use

- "Kabari kalau laptop ini turun di bawah Rp15 juta."
- "Pantau penerbangan ini untuk harga < $500."
- "Beri tahu kalau kamar hotel ini punya opsi refundable."
- Cron tick menyala untuk watch yang sudah ada (langkah 4–6).

Bukan untuk: cek harga sekali jalan ("berapa harganya sekarang") — pakai `web_search`/`web_extract`
langsung. Bukan untuk pemantauan kompetitor massal (puluhan SKU) — itu tugas pipeline scraping.

## Langkah kerja — setup (sekali, foreground)

1. **Kunci item**: URL sumber, product/listing ID, varian, jumlah, lokasi, tanggal, jumlah tamu,
   status member/login, kondisi, penjual, substitusi yang boleh. Selesai bila dua varian tidak
   mungkin tertukar.
2. **Kunci syarat alert**: mata uang, harga all-in vs sebelum pajak, ambang, aturan stok,
   ongkir, refundabilitas, kelas kabin/kamar/tiket, cooldown, tujuan notifikasi. Selesai bila
   contoh sintetis memberi keputusan deterministik.
3. **Baseline hidup**: satu fetch nyata via `web_extract`/`browser_exec`; catat waktu, harga,
   pajak/ongkir, stok, syarat. Jangan schedule sebelum satu fetch berhasil. Tulis kontrak watch ke
   `~/.hermes/price-watches/<slug>.json`, lalu buat job:

```
cronjob(action="create", schedule="every 6h",
        prompt="Load product-price-monitor and run the tick for ~/.hermes/price-watches/<slug>.json",
        deliver=<tujuan user>)
```

## Langkah kerja — tick (tiap run)

4. **Fetch & normalisasi**: pisahkan harga dasar, ongkir, pajak, biaya wajib, total. Konversi
   mata uang hanya dengan kurs bertanggal dan simpan mata uang sumber. Abaikan metadata volatil.
5. **Bandingkan & redam duplikat**: simpan observasi terakhir yang sehat + fingerprint alert.
   Alert hanya saat masuk ambang, stok memenuhi, harga turun material, atau pulih sesuai syarat.
6. **Kirim atau diam**: alert memuat item/varian, harga all-in + mata uang, stok/syarat, ambang,
   waktu ambil, link sumber, ketidakpastian. Jangan pernah mengklaim stok terpesan. Tidak ada yang
   memenuhi → diam (tanpa "masih memantau") kecuali user minta laporan berkala.

## Contoh state + alert

```json
{"slug":"laptop-x", "url":"https://…", "variant":"16GB/512GB", "currency":"USD",
 "threshold_all_in":1000, "baseline":{"ts":"2026-12-21T06:00:00Z","base":949,"shipping":0,
 "tax":76,"total":1025,"stock":"in_stock"}, "last_alert":{"fp":"1025|in_stock|2026-12-20T18:00:00Z"}}
```

```text
[price-watch laptop-x] $1.025 all-in (base $949 + tax $76, free shipping) — still above your $1,000 limit.
Source: https://… | 2026-12-21 06:00 UTC | stock: in_stock
```

## Edge case

- **Fetch gagal/timeout**: state = unknown; laporkan atau lewati, jangan pernah menimpa observasi
  sehat terakhir dengan halaman error.
- **Harga dasar sama, ongkir naik**: bandingkan total, bukan harga rak.
- **Kupon/poin/member price**: hanya dihitung bila syaratnya terpenuhi untuk akun user; catat asumsi.
- **Varian salah**: kalau halaman menampilkan default varian lain, set varian eksplisit atau tandai gagal.
- **Kurs berubah**: tetap laporkan mata uang sumber; tampilkan kurs + waktunya.
- **Rate limit/403**: perlambat, pakai interval lebih panjang; jangan rotasi IP untuk menembus ToS.

## Guardrail

- Batas cadence menghormati rate limit dan ToS situs; tidak ada polling agresif.
- Tidak ada pembelian/booking otomatis; alert hanya memberi tahu.
- Jangan menyimpan data pembayaran atau login di state file.
- Jangan menyatakan item masih tersedia tanpa stok yang terbaca di run itu.

## Kriteria selesai

- [ ] Kontrak watch mengunci item sehingga dua varian tidak tertukar.
- [ ] Satu fetch foreground sukses sebelum job dibuat.
- [ ] Keputusan alert bisa diulang deterministik dari state; duplikat teredam.
- [ ] Fetch gagal tidak menimpa state sehat.
- [ ] Alert memuat harga all-in, mata uang, waktu, link.

## Sumber

- https://price-monitoring.org/data-normalization-promo-parsing-pipelines/tax-shipping-cost-normalization-rules — normalisasi pajak/ongkir ke harga total.
- https://camelcamelcamel.com/support/first_price_watch — pola 3 langkah watch harga.
- https://developers.skyscanner.net/docs/getting-started/rate-limits — rate limit API berbasis key (per detik/menit/bulan).
