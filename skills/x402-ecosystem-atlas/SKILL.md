---
name: x402-ecosystem-atlas
description: 'Use when mining or building x402 directories and APIs.'
version: 1.2.0
author: Hermes Agent
license: MIT
category: payments
tags: [x402, directory, marketplace, trust, payments]
triggers: [cari direktori x402, bangun katalog x402, audit katalog API berbayar]
dependencies: [python3, curl]
metadata:
  hermes:
    category: payments
    tags: [x402, directory, marketplace, trust, payments]
    related_skills: [x402-seller-endpoint, x402-marketplace-listing]
---
# x402 Ecosystem Atlas

Satu peta 259 host ekosistem x402 (explorer, trust, payment, marketplace, registry) + cara meniru dan
memperbaiki katalog milik sendiri. Semua angka berasal dari probe nyata, bukan klaim halaman.

## When to Use

- Butuh menemukan direktori/facilitator/registri x402 baru untuk mendaftarkan produk.
- Butuh membangun layanan setara (trust score, pre-pay check, receipt, marketplace).
- Butuh mengaudit katalog sendiri: produk mati, harga salah, kategori bolong.
- Butuh memilih kanal listing gratis vs berbayar berdasarkan bukti POST, bukan iklan.

- Bukan untuk: menerbitkan endpoint berbayar sendiri (pakai `x402-seller-endpoint`) atau membayar panggilan 402 (pakai `x402-client`); ini peta dan cara meniru direktori.

## Data yang sudah dipanen (2026-12-17)

- 259 host diprobe: **226 hidup**, 173 punya `llms.txt`, 116 punya `openapi.json`, 50 punya
  `.well-known/x402.json`, 49 punya agent card A2A, 12 punya endpoint MCP.
- Berkas: `atlas/DAFTAR.txt`, `atlas/PROBE.jsonl` (status/judul/flag), `atlas/riset/*.md`.
- Cara ulang: `python3 scripts/probe.py` (24 paralel, 8 s timeout, tanpa key).

## Cara kerja (5 langkah)

1. **Panen** — kumpulkan host dari daftar kurasi, `market402.com/operators.json`, llms.txt direktori,
   dan pencarian (HN Algolia, Bing HTML). Buang duplikat berdasarkan host.
2. **Probe** — GET `/`, lalu `/llms.txt`, `/openapi.json`, `/.well-known/x402.json`,
   `/.well-known/agent-card.json`, `/mcp`. Tolak HTML SPA yang menyamar sebagai JSON.
3. **Klasifikasi** — explorer · trust/pre-pay · payment infra · marketplace · registry A2A · data API.
   Tiap kelas punya "cara meniru" di references/. Riset boleh didelegasikan, tetapi hasilnya harus berupa
   berkas di `atlas/riset/` sebelum dilaporkan; kalau anak gagal, jalankan probe yang sama langsung
   (prober 20 host = satu panggilan skrip) — jangan menunggu atau mengklaim hasil yang tidak ada di disk.
4. **Tiru yang terbukti** — endpoint + field yang benar-benar muncul di dokumen; jangan mengarang.
   Bangun versi kita dengan pola `x402_gate` (lihat `references/build-recipes.md`).
5. **Daftarkan** — kirim ke kanal yang punya POST submit nyata, baca galat validasi, perbaiki field,
   ulangi; catat bukti 201/queued (lihat `references/marketplaces-registries.md`).

## Temuan kunci dari panen (2026-12-17)

- Kaya API nyata: `x402-list.com` (26 path, gratis 200 req/menit) · `x402-trust.com` (32 path, $0,005–$0,50,
  respons Ed25519) · `minia2a.uk` (OpenAPI 2.023 path, 2.018 layanan, trial 5 call/wallet).
- API sering di host lain: `402radar.io` → `x402radar.onrender.com`; `atlas.infoharmoni.com` → `ausrine-who.onrender.com`.
- Mati/salah konfigurasi: `x402station.io` (timeout), `x402directory.com` (llms.txt berisi dokumen produk NFT lain).
- Dokumen bisa basi: `scoutscore.ai` menulis "free, no auth" padahal live 402 $0,001 → harga selalu dari quote.
- Tangga harga seragam: katalog/metrik gratis → verdict $0,001–$0,05 → dump/export $0,10–$1,00 → bulk makin murah.
- 402 v2 bisa datang dengan body `{}` (harga hanya di header `PAYMENT-REQUIRED` base64) — parser harus membaca header.

## Rujukan

- `references/tier1-explorers.md` — 17 explorer/direktori dengan endpoint nyata + cara meniru.
- `references/trust-prepay.md` — kelas trust score, pre-pay check, receipt, attestation.
- `references/payment-infra.md` — facilitator, wallet agen, billing/metering, receipt Ed25519.
- `references/marketplaces-registries.md` — skema registrasi nyata + hasil submit kita.
- `references/agent-registries.md` — endpoint registrasi A2A/ERC-8004 yang terbukti terbaca (16 host).
- `references/build-recipes.md` — 8 endpoint baru yang sudah live + template kode + jebakan.
- `references/origin-canonicalization.md` — prosedur menyatukan host kanonik + checklist audit pasca-ganti.
- `scripts/probe.py` — prober 24 paralel untuk daftar host.

## Rujukan lanjutan

- `references/aturan-keras.md`
- `references/jebakan-yang-sudah-menggigit.md`

## Jebakan

- Bazaar bukan satu server pusat: **tiap facilitator** yang mendukung ekstensi ini menyediakan `/discovery/resources`; daftar dari satu facilitator tidak lengkap.
- `GET …/x402/resources` (CDP) hanya menerima `type=http` (satu-satunya yang didukung), `limit` default 100, `offset` untuk halaman; respons membawa `x402Version` 1 atau 2.
- `docs.x402.org` menyebut Bazaar masih tahap awal ("Yahoo search", bukan "Google") — field/endpoint bisa berubah; simpan tanggal probe dan jangan menganggap skema stabil.

## Verifikasi

- `python3 scripts/probe.py <host>` exit 0 dan `atlas/PROBE.jsonl` bertambah satu baris berisi status nyata (200/404/timeout).
- Uji host mati yang dikenal (`x402station.io`) → tercatat timeout; host hidup → 200 dan flag `llms.txt`/`openapi.json` sesuai hasil GET.
- Parser 402 membaca header `PAYMENT-REQUIRED` base64 walau body `{}`; uji dengan body kosong → harga tetap terbaca.
- Kontrol negatif: halaman HTML SPA yang menyamar sebagai JSON wajib ditolak, bukan disimpan sebagai openapi.json.
- Semua angka di laporan berasal dari `PROBE.jsonl` di disk, bukan dari klaim halaman.

## Sumber diperiksa

- `https://github.com/x402-foundation/x402/blob/main/specs/x402-specification-v2.md` — spesifikasi v2: skema `exact`/`upto`/`batch-settlement`, antarmuka facilitator, pertimbangan replay (dibuka 2026-12-21).
- `https://docs.x402.org/core-concepts/http-402` — konsep dasar HTTP 402 x402 (hasil pencarian 2026-12-21).
- `https://docs.x402.org/extensions/bazaar` — deskripsi Bazaar, facilitator menyediakan `/discovery/resources`, status early development (dibuka 2026-12-21).
- `https://docs.cdp.coinbase.com/api-reference/v2/rest-api/x402-facilitator/list-x402-resources` — parameter `type`/`limit`/`offset`, `x402Version` 1|2, bentuk `items` (dibuka 2026-12-21).
- `https://docs.cdp.coinbase.com/x402/bazaar` — Agentic Market/direktori publik + discovery extension (dibuka 2026-12-21).
