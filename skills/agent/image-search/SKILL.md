---
name: image-search
description: "Use when finding public image URLs by text query."
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [image, search, cdn, attribution, artifact, feed]
metadata:
  hermes:
    category: agent
---

# Image Search

Search the web by text query for image URLs and source pages for feeds, artifacts, and visual references.
Does not identify a supplied image or person.

## When to use

- User minta "carikan gambar <topik>" / butuh URL gambar publik untuk Feed, Artifact, atau referensi visual.
- Perlu query berbahasa tertentu (`--language fr`, `ja`, `id`) atau beberapa hasil untuk dipilih.
- Perlu sumber halaman untuk atribusi (`page_url`) sebelum memakai gambar di keluaran.
- **Bukan untuk:** reverse image search / identifikasi orang atau barang dari foto yang diberikan (pakai
  `photo-edit-toolkit` / `vision_analyze`); mengunduh dan menyimpan gambar permanen tanpa preflight
  (skill ini hanya mengembalikan locator); membuat gambar baru (pakai `wiro-seedream` / `dalle`).

## Alur kerja

1. **Susun query teks** — deskriptif, bahasa sesuai kebutuhan; tentukan `--max-results` (default masuk akal 5).
2. **Jalankan CLI** — hasil terstruktur, field yang tidak tersedia dihilangkan.
3. **Baca URL**:
   - `media_url` — locator gambar sumber publik, URL gambar penuh yang diutamakan.
   - `thumbnail_cdn_url` — preview CDN Meta, cadangan bila `media_url` tidak ada; cache, bukan salinan durabel.
   - `media_handle` dan `candidate_ref` — internal, tidak bisa dirender. Jangan di-fetch/ditampilkan/dioper sebagai URL.
   - `page_url` — halaman sumber; simpan untuk provenance/atribusi.
4. **Pilih** hasil yang paling cocok dengan permintaan, bukan yang pertama. Hanya hasil dengan `media_url` atau
   `thumbnail_cdn_url` yang dikembalikan; abaikan yang tanpa keduanya.
5. **Untuk Artifact** — lakukan preflight URL dan unduh satu per satu (lihat Perintah nyata), lalu salin byte ke
   penyimpanan milik Artifact. Feed boleh memakai URL remote yang cocok.
6. **Laporkan** URL terpilih + `page_url`; sebut bila hanya tersedia thumbnail CDN.

## Perintah nyata

```sh
# pencarian dasar
/opt/hatch/bin/image-search "Golden Gate Bridge at sunset" --max-results 5

# bahasa hasil
/opt/hatch/bin/image-search "Paris architecture" --max-results 5 --language fr

# preflight seperti browser (referer lintas-origin), lalu unduh satu per satu dengan timeout terbatas
curl -fsSLI -A 'Mozilla/5.0' \
  -H 'Accept: image/png,image/jpeg,image/gif,image/webp,image/*;q=0.5' \
  -H 'Referer: <any-https-origin-that-is-not-the-image-host>' '<image-url>'
curl -fsSL --connect-timeout 10 --max-time 60 -A 'Mozilla/5.0' \
  -H 'Accept: image/png,image/jpeg,image/gif,image/webp,image/*;q=0.5' \
  -o '<dest-file>' '<image-url>'

# verifikasi hasil benar-benar gambar, bukan HTML error
file '<dest-file>'
```

Terima hanya `2xx` final yang content-type dan magic file-nya gambar, lalu salin byte itu ke storage milik
Artifact. Utamakan PNG/JPEG: WEBP boleh kecuali di dokumen Word, AVIF kecuali di halaman web (ditolak saat
share tanpa retry yang memperbaiki); HEIC dikonversi ke JPEG di mana pun. Tolak URL yang hotlink-blocked,
kedaluwarsa, redirect, 403/404, bukan gambar, ber-watermark, atau tidak stabil.

## Jebakan

- **Hotlink**: host yang dilindungi hotlink melayani fetch biasa tetapi menolak permintaan yang tampak dari
  halaman orang lain. Referer salah = URL terlihat jalan hari ini, rusak setelah Artifact dikirim.
- **Query string jangan diubah**: pakai locator byte-for-byte; jangan hapus/rewrite query agar "terlihat lebih rapi".
  Pre-approval hasil pencarian mencatat path+query persis, jadi GET/HEAD byte-for-byte biasanya boleh.
- **Thumbnail CDN bukan arsip**: jangan perlakukan `thumbnail_cdn_url` sebagai salinan durabel.
- **Gagal fetch ≠ ganti gambar**: jangan terus retry atau mengganti dengan gambar lokal lain yang tak terkait.
- Jika tidak ada `media_url` sederhana yang berhasil, pertimbangkan `media_url` ber-query atau `thumbnail_cdn_url`.
- **Path CLI**: di sebagian mesin `/opt/hatch/bin/image-search` tidak ada. Cek dulu
  `command -v image-search || ls /opt/hatch/bin`; jangan mengklaim sudah mencari bila biner tidak ada.
- **Ini text-to-image search**, bukan reverse identification. Jangan dipakai mengidentifikasi orang tak dikenal
  dari foto yang diberikan.
- URL yang bisa dirender tapi ber-watermark tetap harus ditolak untuk Artifact.

## Verifikasi

- Jalankan CLI 2× dengan query sama; jumlah dan urutan hasil stabil (bukan sekali jalan).
- Setiap URL yang dipakai lolos `curl -fsSLI` → `2xx`, `file` melaporkan image, tidak ada redirect ke host lain.
- Uji satu kasus salah: URL 404/non-image harus ditolak oleh preflight, bukan diteruskan ke Artifact.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/win4r/MuseAI-Skills/blob/main/opt/hatch/skills/image-search/SKILL.md
- https://ahel.ai/catalog/item/image-search-win4r
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Referer
