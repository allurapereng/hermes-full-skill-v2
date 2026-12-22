---
name: hx-cdp-bazaar-x402
description: 'Use when listing a resource on Coinbase x402 Bazaar.'
vendor: hers-ditulis-ulang
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Bazaar CDP — kenapa resource kamu tidak muncul dan cara membuktikannya

Ditulis ulang dari `x402-bazaar-check` (epistemedeus) + pengalaman lapangan 20 Des 2026 pada 170
resource sendiri. Inti: **tidak ada form pendaftaran**. Indeks hanya lahir dari 402 yang metadata
`extensions.bazaar`-nya sah + satu settle lewat fasilitator CDP.

## When to Use

- Resource x402 sudah 402 tapi tidak muncul di `api.cdp.coinbase.com/.../discovery`.
- Mau memeriksa apakah tantangan 402 lolos syarat Bazaar TANPA membayar.
- Mencari tahu kenapa validator bilang `cannot unmarshal array into ... map[string]interface{}`,
  `returns_402` gagal, atau settle tidak mengait ke resource.
- Bukan untuk: menagih pembayaran (pakai `x402-client`) atau mengisi direktori lain (pakai `daftar69`).

## Alur kerja

1. **Pastikan endpoint benar-benar 402** untuk request yang akan di-crawl (bukan 400/200).
2. **Cek metadata `extensions.bazaar`** dan bentuk `accepts[]`; perbaiki tipe JSON (array vs objek).
3. **Validasi tanpa bayar** lewat `POST /platform/v2/x402/validate`; baca `valid`,
   `simulation.outcome`, dan `preflight[]` yang gagal.
4. **Perbaiki preflight yang gagal** satu per satu; ulangi validasi sampai `valid:true` +
   `simulation.outcome:"accepted"`.
5. **Settle sekali dengan burner** (bukan `payTo` sendiri) dan pastikan `paymentPayload.resource`
   dikirim.
6. **Buktikan lewat discovery** (`/discovery/search`), bukan dari `valid:true`. Catat waktu cek:
   15 menit, 3 jam, 24 jam.

## Periksa tanpa bayar (tanpa API key)

```bash
curl -s -X POST https://api.cdp.coinbase.com/platform/v2/x402/validate \
  -H 'Content-Type: application/json' \
  -d '{"resource":"https://data-bot.my.id/x402/foo.php","method":"GET"}' \
  | jq '{valid, simulation, fails:[.preflight[]|select(.passed==false)|.check]}'
```

- `valid:true` + `simulation.outcome:"accepted"` = siap diindeks setelah 1 settle CDP.
- 25 preflight mencakup: url_https, returns_402, valid_json, x402_version 2, PAYMENT-REQUIRED
  header, accepts[*] (scheme/network/asset/amount/payTo/maxTimeoutSeconds), has_bazaar_extension,
  bazaar.info, parse.

## Cacat yang PALING sering (kukenal dari 170 resource sendiri)

1. `queryParams` / `schema.properties...properties` dikirim PHP sebagai array kosong `[]`; skema
   CDP minta OBJEK → validator bilang `cannot unmarshal array into ... map[string]interface{}`.
   Perbaikan: `empty($qp) ? new stdClass() : $qp` (dua tempat!).
2. Settle sah tapi `paymentPayload.resource` tidak dikirim → CDP tak punya kaitan settle↔resource.
3. Self-send dilarang CDP (`from == to`) → settle harus dari dompet lain (burner), bukan payTo.
4. Bentuk v1 di resource ber-query panjang sering `settlement_failed` → pakai x402 v2
   (eip155:8453 + accepted).
5. Endpoint harus benar-benar 402 saat di-crawl; 400/200 = bukan kandidat.

## Bukti sesudah benar

```
/discovery/search?query=data-bot.my.id → 9 slug muncul (produk lama) ; hitung ulang 30+ mnt lalu 3 jam
/discovery/resources?limit=200&offset=N → paginasi 4000 entri; cari domain sendiri
```

```bash
# $CDP_BASE mengikuti base validate: https://api.cdp.coinbase.com/platform/v2/x402
CDP_BASE=https://api.cdp.coinbase.com/platform/v2/x402

# search hanya menghormati limit<=10; hitung yang domainnya cocok
curl -s "$CDP_BASE/discovery/search?query=data-bot.my.id&limit=10" \
  | jq '[.resources[]? | select(.resource | contains("data-bot.my.id"))] | length'

# daftar penuh: paginasi 200 per halaman, cari domain sendiri di tiap halaman
curl -s "$CDP_BASE/discovery/resources?limit=200&offset=0" | jq '.resources | length'
```

CDP TIDAK punya endpoint tulis (`discovery/register`, `bazaar/register`, `resources`, `listings`
semua `not_found`). Jeda indeks: dokumen resmi menyebut ±6 jam untuk peringkat; pengamatan: slug
lama baru muncul setelah berhari-hari.

## Jebakan

- `validate` tidak butuh API key — jangan tulis kunci di sana.
- `discovery/search` hanya menghormati `limit<=10`: `limit=50` mengembalikan `resources: []`
  walau ada hasil, dan terbaca seperti "tidak terindeks". Pakai `limit=10` lalu hitung yang
  domainnya cocok.
- Endpoint gratis (membalas 400) tidak akan pernah lolos `returns_402`; jangan diperbaiki —
  keluarkan dari target. Uji massal boleh: validasi seluruh katalog (paralel 6) dan simpan
  per-slug, jangan menebak satu-satu.
- Indeks bukan langsung: jangan bayar ulang 100× untuk "memicu" (biaya nyata, hasil belum tentu).
- Jangan mengklaim "listed" dari `valid:true`; pelaporan sah hanya dari `/discovery/search`
  hasil bacaan.
- Dokumentasi CDP berpindah: `x402/bazaar` sekarang mengarah ke `buyer/discover-services` /
  `seller/get-discovered`; jangan mengutip path lama sebagai kontrak.

## Verifikasi

- Simpan keluaran validator (valid, simulation) ke berkas per slug; bandingkan sebelum/sesudah.
- Satu settle burner → cek search pada 15 mnt, 3 jam, 24 jam; catat kapan muncul.
- `fails` kosong dan `simulation.outcome:"accepted"` sebelum menyatakan siap.
- Bukti akhir berupa respons `/discovery/search` yang memuat slug, bukan tangkapan `validate`.
- Uji negatif: endpoint yang membalas 200/400 harus gagal di `returns_402`; jangan dianggap kandidat.

## Rujukan

- `references/` (jika ada)

## Sumber

- https://docs.cdp.coinbase.com/x402/seller/get-discovered — syarat listing tanpa form, `declareDiscoveryExtension`.
- https://docs.cdp.coinbase.com/x402/buyer/discover-services — katalog Agentic Market dan cara pencarian.
- https://github.com/coinbase/x402 — spesifikasi protokol x402 dan paket SDK.
- https://agentic.market/ — direktori publik untuk memeriksa apakah resource sudah tampil.
