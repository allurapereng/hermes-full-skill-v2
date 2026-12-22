---
name: actual-setup
description: 'Use when configuring Actual Computer as Hermes provider.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, inference, actual, hermes, provider]
triggers:
  - actual.inc
  - actual computer
  - actual relay
  - ACTUAL_API_KEY
dependencies:
  - hermes-agent
  - curl
  - jq
metadata:
  hermes:
    category: devops
---

# Actual Computer — provider inference pribadi

[actual.inc](https://actual.inc) mengubah hardware milik pengguna menjadi cluster
inference dan mengekspos API OpenAI-compatible lewat dua jalur: relay terenkripsi
`https://api.actual.inc` (kunci `ac_`) dan daemon lokal `http://127.0.0.1:8080`
(tanpa auth di loopback). Skill ini tidak menginstal daemon — otorisasi device
butuh manusia di browser.

## When to use

- Pengguna ingin menambah actual.inc sebagai provider inference (relay atau lokal).
- Pengguna punya kunci `ac_` dan ingin Hermes diarahkan ke cluster Actual-nya.
- Ingin inferensi sepenuhnya lokal via daemon Actual (`127.0.0.1:8080`).
- Troubleshooting: request Actual gagal 400 misterius atau stream kosong.

Bukan untuk: menyiapkan Ollama/vLLM biasa (pakai `local-llm-provider-setup`),
menginstal daemon tanpa persetujuan pengguna, atau memakai `custom_providers` untuk
nama `actual` (provider bawaan Hermes sudah memiliki nama itu).

## Langkah kerja

1. Verifikasi Hermes punya provider bawaan: id `actual`, alias `actual-computer`,
   `actualcomputer`, `aci`. Jangan daftarkan sebagai `custom_providers`; provider bawaan
   menangani normalisasi base URL, transport Responses, dan mode lokal tanpa auth.
2. Mode relay: minta pengguna membuat kunci `ac_` di https://actual.inc/user/keys,
   lalu set `ACTUAL_API_KEY` di environment (jangan ditulis ke file/commit).
3. Mode lokal: pengguna menjalankan `curl -fsSL "https://actual.inc/install" | bash`,
   lalu `actual` dan membuka URL `https://actual.inc/device?code=...`. Kode kedaluwarsa
   5 menit; minta yang baru dengan menjalankan `actual` lagi. JANGAN mengarang email atau
   mengotorisasi atas nama pengguna.
4. Cek kesehatan di komputer yang melayani: `actual status`, `actual models list`,
   `actual relay status`; nyalakan relay dengan `actual relay on` bila mati.
5. Daftar model lewat API:
   ```bash
   export ACTUAL_API_BASE="https://api.actual.inc"
   curl -fsS "$ACTUAL_API_BASE/v1/models" -H "Authorization: Bearer $ACTUAL_API_KEY" | jq '.data[] | {id, selector, loaded, clusters}'
   ```
6. Pilih `id` atau `selector` (`mdl_...`) dan `cluster_id` dengan `loaded: true`;
   pin cluster dengan header `X-Cluster-ID` (di config: `providers.actual.extra_headers`).
7. Uji lewat Hermes: `hermes chat -Q -q "Reply with exactly: ACTUAL_OK" --provider actual -m MODEL`,
   lalu `hermes status` untuk melihat `key_source` (lokal: `local-offline`).

| Thing | Value |
|---|---|
| Hosted relay | `https://api.actual.inc/v1` |
| Local daemon | `http://127.0.0.1:8080/v1` (tanpa auth di loopback) |
| Key env var | `ACTUAL_API_KEY` (`ac_...`) |
| Base URL env var | `ACTUAL_BASE_URL` (loopback ⇒ mode lokal) |
| Transport | Responses API (`codex_responses`) — bawaan, jangan ditimpa |
| Cluster pinning | `X-Cluster-ID` header |
| Ukuran model | 0.5B Q4 ~470MB (mainan), 7–8B Q4 ~4.5GB (harian), 32B ~20GB |

## Edge case

- **400 misterius / stream kosong**: model belum `loaded: true`, atau `X-Cluster-ID`
  menunjuk cluster yang tidak punya model itu. Cek `/v1/models` ulang.
- **Inventory kosong**: komputer belum tersambung atau belum ada model terinstal;
  `actual status` dan `actual models list` di komputer tersebut.
- **Cluster lebih dari satu komputer**: muat model dari kartu **Models** cluster, bukan
  dari satu node.
- **`code` kedaluwarsa**: minta pengguna menjalankan `actual` lagi; jangan pakai URL lama.
- **Loopback di container lain**: `127.0.0.1` di dalam container bukan host; pakai
  host-gateway atau jalankan Hermes di host yang sama.
- **Jangan menebak endpoint**: `/v1/models` publik tidak menyediakan route manajemen
  cluster/model; itu hanya lewat CLI `actual` di komputer terautentikasi.

## Guardrail

- Jangan pernah menulis, meng-echo, atau meminta password/kunci di chat; kunci `ac_`
  hanya lewat environment pengguna.
- Jangan mengotorisasi device atas nama pengguna atau mengarang alamat email.
- Jangan menimpa `providers.actual.*` sebagai custom provider; bisa bentrok dengan bawaan.
- Jangan mengklaim inferensi lokal aktif sebelum `hermes status` menunjukkan mode lokal.

## Kriteria selesai

- [ ] `actual status`/`actual relay status` sehat di komputer yang melayani (bila ada akses).
- [ ] `/v1/models` mengembalikan model dengan `loaded: true` (atau alasan jelas bila kosong).
- [ ] `hermes chat --provider actual -m MODEL` menjawab `ACTUAL_OK`.
- [ ] `hermes status` menunjukkan provider `actual` dengan `key_source` yang diharapkan.

## Sumber

- https://actual.inc/docs/api-quickstart
- https://actual.inc/docs/api-keys
- https://actual.inc/docs/private-relay
- https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/skills/optional/devops/devops-actual-setup.md

Referensi lokal: `references/how-to-run.md`, `references/pitfalls.md`, `references/opencode.md`.
