---
name: gif-search
description: 'Use when finding reaction GIFs via Tenor API and curl.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [media, gif, tenor, curl, search]
triggers: ["cari gif", "reaction gif", "tenor api", "gif untuk chat"]
dependencies: ["curl", "jq", "TENOR_API_KEY"]
metadata:
  hermes:
    category: media
---

# GIF Search — Tenor API v2 lewat curl + jq

Cari dan unduh GIF langsung dari API Tenor. Tanpa SDK. **Peringatan 2026**: Tenor tidak lagi
menerima pendaftaran API client baru (per Jan 2026, halaman quickstart); kunci lama masih
berfungsi, kunci baru tidak bisa dibuat.

## When to use

- Cari GIF reaksi/ekspresi untuk chat, slide, atau konten, lalu unduh file-nya.
- Butuh URL GIF langsung (`media_formats.gif.url` / `tinygif.url`) untuk markdown.
- Bukan untuk: membuat/mengedit animasi sendiri (`video-motion-arsenal`), mencari stok foto
  (`image-search`), atau mengunduh video panjang.

## Prasyarat & kunci

```bash
curl --version && jq --version
# .env: TENOR_API_KEY=...
echo "TENOR_API_KEY=${TENOR_API_KEY:+set}"
```
- Kunci dicari di Google Cloud Console → enable Tenor API. **Bila belum punya kunci, jangan
  buang waktu mendaftar**: pendaftaran client baru ditutup sejak Jan 2026.
- Alternatif: endpoint Tenor-compatible milik GIPHY (ganti base URL), atau pakai GIPHY API
  langsung; keduanya butuh kunci GIPHY yang bisa dibuat.

## Perintah inti

```bash
# Cari + ambil URL (pakai -G --data-urlencode agar encoding benar)
curl -sG "https://tenor.googleapis.com/v2/search" \
  --data-urlencode "q=thumbs up" \
  -d "limit=5" -d "media_filter=gif,tinygif" -d "contentfilter=high" \
  -d "locale=en_US" -d "key=${TENOR_API_KEY}" \
  | jq -r '.results[] | [.id, .content_description, .media_formats.gif.url] | @tsv'

# Unduh hasil teratas
URL=$(curl -sG "https://tenor.googleapis.com/v2/search" --data-urlencode "q=celebration" \
  -d "limit=1" -d "key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.gif.url')
test -n "$URL" && curl -sL "$URL" -o celebration.gif

# Metadata ringkas (dims, judul, preview)
curl -sG "https://tenor.googleapis.com/v2/search" --data-urlencode "q=cat" -d "limit=3" \
  -d "key=${TENOR_API_KEY}" \
  | jq '.results[] | {title: .content_description, dims: .media_formats.gif.dims,
                      gif: .media_formats.gif.url, tiny: .media_formats.tinygif.url}'
```

Endpoint lain di base yang sama: `/v2/featured`, `/v2/categories`, `/v2/trending_terms`,
`/v2/autocomplete`, `/v2/register-share`, `/v2/posts` (by ID).

## Parameter

| Parameter | Isi |
|---|---|
| `q` | Query; encode dengan `--data-urlencode` (jangan tempel `+` manual) |
| `limit` | 1-50 (default 20) |
| `key` | API key dari `$TENOR_API_KEY` |
| `client_key` | Identitas integrasi (disarankan Google agar ranking membaik) |
| `media_filter` | `gif`, `tinygif`, `mp4`, `tinymp4`, `webm`, `nanogif` |
| `contentfilter` | `off`/`low`/`medium`/`high` — default `off`; pakai `high` untuk konten publik |
| `locale` | `en_US`, `id_ID`, `fr`, ... |
| `country` | `US`, `ID`, ... |
| `searchfilter` | `sticker` untuk stiker, bukan GIF |
| `random` | `true` untuk hasil acak (dengan `q` atau `pos`) |

Format media: `gif` (kualitas penuh), `tinygif` (preview ringan), `mp4`/`tinymp4`/`webm` (lebih
kecil), `nanogif` (thumbnail).

## Langkah kerja

1. Cek kunci ada; kalau kosong dan ada `TENOR_API_KEY` lama di `.env`, pakai itu.
2. Jalankan pencarian dengan `contentfilter=high` + `media_filter` sesuai kebutuhan
   (chat: `tinygif`; file: `gif`).
3. Periksa `results` tidak kosong; kalau kosong, ubah query (sinonim, 2-3 kata) sebelum menyerah.
4. Simpan `id`, deskripsi, dan URL yang dipakai di catatan; unduh dengan `curl -sL` dan cek
   `file`/ukuran > 0.
5. Untuk markdown, pakai URL langsung `![deskripsi](url)`; untuk chat, `tinygif` lebih ringan.

## Edge cases

- **HTTP 400 `API key not valid`**: kunci salah/terhapus — bukan berarti parameter salah.
- **HTTP 429**: rate limit; tunggu dan kurangi `limit`, jangan loop retry.
- **`results: []`**: query terlalu sempit; coba kata yang lebih umum atau bahasa Inggris.
- **Kunci tidak tersedia**: laporkan; tawarkan GIPHY (Tenor-compatible) atau minta kunci.
  Jangan mengarang URL GIF.
- **GIF tidak mau tampil di klien**: coba `mp4`/`webm`; sebagian klien memblokir hotlink.
- **Konten sensitif**: `contentfilter=high` tetap bukan jaminan; periksa `content_description`
  dan jangan mengirim yang tidak pantas ke kanal publik.

## Guardrail

- Jangan menulis kunci ke file yang di-commit atau ke keluaran yang ditampilkan.
- Jangan mengotomatiskan pengiriman GIF tanpa persetujuan user di chat publik.
- Jangan mengklaim "bebas lisensi"; GIF tetap karya pihak lain — cek ketentuan Tenor/uploader
  untuk penggunaan komersial.
- Jangan mengakali rate limit dengan banyak kunci.

## Kriteria selesai

- [ ] Pencarian mengembalikan >= 1 hasil, dengan `content_description` diperiksa.
- [ ] File terunduh > 0 byte dan bisa dibuka (atau URL diserahkan setelah dicek 200).
- [ ] Sumber/kunci tidak bocor di keluaran; URL + id dicatat.
- [ ] Bila kunci tidak ada: langkah berikutnya (GIPHY/kunci user) disebut, bukan URL karangan.

## Sumber

Dibuka 21 Des 2026 (query dork: "Tenor API v2 search media_formats",
"Google Tenor API key quickstart", "tenor api v2 contentfilter locale parameters"):

- Tenor — Endpoints (search/featured/categories/trending/autocomplete; parameter
  `contentfilter`, `media_filter`, `locale`, `country`, `client_key`):
  https://developers.google.com/tenor/guides/endpoints
- Tenor — Quickstart ("As of Jan 2026, we are no longer accepting new API clients"):
  https://developers.google.com/tenor/guides/quickstart
- GIPHY — Tenor compatibility API guide (migrasi base URL):
  https://developers.giphy.com/docs/api/tenor-migration
- Cek kunci langsung: `curl -sG https://tenor.googleapis.com/v2/search -d q=cat -d key=test`
  → `API key not valid` (400) membuktikan endpoint dan nama parameter benar (21 Des 2026).
