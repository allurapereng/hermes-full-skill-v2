---
name: videodb-skills
description: 'Use when uploading or searching video with VideoDB.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [video, videodb, sdk, transcription, search, mcp]
triggers:
  - upload video lalu cari momen berdasarkan ucapan atau adegan
  - butuh transkrip, subtitle, atau klip dari video panjang
  - integrasi VideoDB lewat Python SDK atau MCP
dependencies:
  - python >= 3.9
  - videodb (pip)
  - VIDEO_DB_API_KEY
metadata:
  hermes:
    category: software-development
    tags: [video, videodb, sdk, search]
---

# VideoDB — video sebagai data yang bisa dicari

VideoDB mengindeks video (ucapan, scene, transcript) sehingga bisa dicari dan
dipotong lewat API. Untuk agen, ada dua jalur: MCP server (tanpa kode) atau
Python SDK (untuk pipeline sendiri).

## When to use

- User memberi URL/file video dan minta dicarikan momen atau dibuat klip.
- Butuh transkrip/subtitle atau ringkasan isi video.
- Perlu pipeline yang mengindeks banyak video dan mencari lintas koleksi.

**Bukan untuk:** editing video lokal offline tanpa unggah (pakai ffmpeg),
video yang tidak boleh keluar dari mesin (data sensitif), atau sekadar
memutar video.

## Langkah kerja

1. Dapatkan API key dari https://console.videodb.io (kredit awal gratis) dan
   simpan sebagai env, jangan ditulis di kode:
   ```bash
   read -rsp "VideoDB API key: " VIDEO_DB_API_KEY; echo
   export VIDEO_DB_API_KEY
   ```
2. Pasang SDK: `pip install videodb`.
3. Koneksi dan unggah:
   ```python
   import os, videodb
   conn = videodb.connect(api_key=os.environ["VIDEO_DB_API_KEY"])
   coll = conn.get_collection()
   video = coll.upload(url="https://example.com/video.mp4")
   print(video.id, video.length)
   ```
4. Indeks lalu cari (cek nama method di docs versi SDK terpasang):
   ```python
   video.index_spoken_words()
   results = coll.search(query="anggaran kuartal ketiga")
   ```
5. Untuk klip/subtitle, buat `video.generate_clip(...)` atau `add_subtitle(...)`
   sesuai docs; verifikasi hasil dengan membuka URL stream.
6. Kalau memakai MCP: `claude mcp add --transport http videodb https://mcp.videodb.io/mcp`
   lalu login sekali; jangan menaruh API key di prompt.

## Edge case

- Video panjang: indexing memakan waktu dan kredit; cek `video.length` dan
  mulai dari potongan sebelum mengindeks penuh.
- URL yang butuh login (YouTube private, Google Drive) tidak bisa diunggah
  langsung; minta file atau URL publik.
- Kredit habis → error otorisasi, bukan error jaringan; cek dashboard.
- Nama method bisa berbeda antar versi SDK; `pip show videodb` dan docs adalah
  sumber kebenaran, bukan contoh lama.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
  dari mesin.
- Jangan menulis API key ke file atau commit.
- Jangan mengklaim transkrip akurat tanpa memeriksa sampel hasil.
- Jangan menghapus koleksi/video user tanpa konfirmasi.

## Kriteria selesai

- Koneksi terbukti (upload atau list koleksi mengembalikan ID nyata).
- Query pencarian mengembalikan momen yang bisa diverifikasi di video.
- Output (klip/subtitle/transcript) bisa dibuka dan sesuai permintaan.

## Sumber

- https://docs.videodb.io/pages/getting-started/agent-skills
- https://github.com/video-db/videodb-python
- https://docs.videodb.io/pages/getting-started/quickstart
