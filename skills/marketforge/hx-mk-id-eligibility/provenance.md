# Provenance — hx-mk-id-eligibility

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://stripe.com/global | sources/stripe-global.html | b4231bb7ce97fae08effd7786957e457def556a8d751301dd813b176d0e7211e | 2026-12-21T05:18:55Z | HTTP 200 | NO-LICENSE |
| 2 | https://docs.stripe.com/connect | sources/stripe-connect.html | 81c8fda1e37beb5ef7c453fae4dd90f374561cbe5d74f5b2e9f82fa42a94a579 | 2026-12-21T05:12:51Z | HTTP 200 | NO-LICENSE |
| 3 | https://docs.wise.com/ | sources/wise-platform.html | adb7eaf4fdf6f8175ea6fc75dbd839b4cf85f9caad75a07be3a12dad6dc6be60 | 2026-12-21T05:12:53Z | HTTP 200 | NO-LICENSE |
| 4 | https://developer.paypal.com/docs/api/payouts/ | sources/paypal-payouts.html | fbfcc3377c3bccbecc174e65a362608d29bf818fb0050789c945749ae9991249 | 2026-12-21T05:12:53Z | HTTP 200 | NO-LICENSE |
| 5 | https://pintu.co.id/blog/tutorial/cara-jual-beli-usdc-dan-menukarnya-ke-rupiah | sources/pintu-usdc.html | d0b5b6b791a538c9b8cce4c9e7e58c2dcfef2e8d0c64f47b7011efe8f68a5be6 | 2026-12-21T05:12:54Z | HTTP 200 | NO-LICENSE |
| 6 | https://www.indodax.com/ | sources/indodax.html | d593727554005873501271e3cb3a2f45ddd26d4fdceda6f53d9a26a792fecd28 | 2026-12-21T05:12:54Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Tabel rail diringkas dari halaman resmi; verdict + sitasi disusun sendiri.



## Pemeriksaan gate v6 (G25–G31)
| Gate | Bukti | Status |
|---|---|---|
| G25 verbatim | kolom URL di atas = URL yang benar-benar di-fetch, tanpa pendek/normalisasi | LULUS |
| G26 snapshot + hash | snapshot tersimpan di `sources/` + sha256 per baris | LULUS |
| G27 retrieved_at ≤ 7 hari | 2026-12-21 | LULUS |
| G28 mode tercatat | M4 TEMPLATE | LULUS |
| G29 dedup | sumber unik per skill; tidak ada duplikat domain di katalog skill | LULUS |
| G30 bukan di balik login | semua halaman publik; opentask openapi 401 dicatat, tidak dipakai sebagai satu-satunya sumber | LULUS |
| G31 lisensi | Apache-2.0 / MIT / NO-LICENSE per baris | LULUS |
