---
name: xurl
description: "Use when posting or reading X via the xurl CLI."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [social-media, x, twitter, xurl, api, cli]
triggers:
  - "post/reply/search di X lewat CLI"
  - "xurl auth status / xurl post"
  - "upload media lalu tweet"
dependencies: [xurl CLI, ~/.xurl/auth.yml (diisi user)]
metadata:
  hermes:
    category: social-media
---

# xurl — X (Twitter) API via the Official CLI

`xurl` adalah CLI curl-style untuk X API v2: shortcut (post, reply, search, like, timeline)
dan akses mentah ke endpoint `/2/...`. Semua output JSON.

## When to use

- User minta posting, membalas, quote, mencari, atau membaca thread X.
- Perlu upload media lalu membuat tweet.
- Perlu membaca timeline/mentions atau mengelola bookmark/like/follow.
- Butuh akses endpoint v2 yang belum ada shortcut-nya.

**Bukan untuk:** scraping X tanpa API; spam follow/DM massal; mengelola akun orang lain;
menyimpan atau membaca kredensial (`~/.xurl`) — itu urusan user di mesinnya; XChat/DM
sensitif tanpa persetujuan eksplisit.

## Prasyarat

- `xurl` terpasang dan `xurl auth status` menunjukkan minimal satu app + token.
- Kredensial didaftarkan **user di luar sesi agen**; agen tidak pernah memasukkannya.
- Jika belum: user menjalankan `xurl auth apps add ...` dan `xurl auth oauth2 --app NAME`
  (untuk mesin remote/tanpa browser: tambah `--headless`, lalu tempel URL redirect).

```bash
curl -fsSL https://raw.githubusercontent.com/xdevplatform/xurl/main/install.sh | bash
# atau: brew install --cask xdevplatform/tap/xurl / npm i -g @xdevplatform/xurl / go install ...
xurl --help && xurl auth status
```

## Langkah kerja

1. **Cek auth tanpa membocorkan apa pun.** `xurl auth status`; jangan membaca
   `~/.xurl/auth.yml` atau `keys.yml`.
2. **Verifikasi identitas.** `xurl whoami` → pastikan akun yang benar.
3. **Baca dulu, tulis kemudian.** `search`, `read`, `timeline`, `mentions` untuk konteks.
   Untuk posting/balasan, tampilkan draf ke user dan minta persetujuan.
4. **Eksekusi.** Post/reply/quote; untuk media: `xurl media upload` lalu `--media-id`.
5. **Verifikasi read-back.** Ambil ID hasil lalu `xurl read <id/url>` atau `GET /2/tweets/:id`
   untuk memastikan teks/attachment benar. Jangan mengandalkan exit code saja.
6. **Catat hasil.** Kembalikan URL/ID posting ke user; jangan menyimpan token.

## Contoh

```bash
# cek & identitas
xurl auth status
xurl whoami

# baca
xurl search "topic of interest" -n 10
xurl read https://x.com/user/status/1234567890
xurl mentions -n 20

# tulis (setelah disetujui)
xurl post "Hello from the CLI"
xurl reply 1234567890 "Here are my thoughts..."

# media
xurl media upload photo.jpg
xurl post "Check out this photo!" --media-id MEDIA_ID

# raw endpoint
xurl /2/users/me
xurl -X POST /2/tweets -d '{"text":"Hello world!"}'
xurl --app staging /2/users/me
```

## Edge case

- **`auth status` kosong.** Jangan mencoba membaca file kredensial. Berhenti dan minta user
  menjalankan `xurl auth oauth2 --app NAME` di mesinnya (atau `--headless` untuk remote).
- **Remote/headless.** `--headless` mencetak URL otorisasi dan membaca redirect URL/kode yang
  ditempel; jangan minta user menempel token di chat.
- **Scope kurang (403).** Aplikasi X butuh permission yang tepat (mis. write, media.write);
  user harus memperbaikinya di Developer Console.
- **Rate limit 429.** Hormati `x-rate-limit-reset`; jangan loop.
- **Streaming.** Endpoint streaming terdeteksi otomatis; paksa dengan `-s`. Jangan biarkan
  stream terbuka tanpa batas waktu.
- **Multi-app.** `--app` untuk override sekali pakai; `xurl auth default prod alice` untuk
  default. Pastikan tidak salah akun sebelum posting.
- **Tweet gagal setelah upload media.** Media ID bisa dipakai ulang; jangan upload berulang
  tanpa cek.
- **Balasan ke thread panjang.** Baca konteks lengkap dulu; jangan membalas pesan terakhir
  tanpa membaca di atasnya.

## Guardrail (wajib)

- **Jangan pernah membaca, mencetak, merangkum, atau mengirim isi `~/.xurl/`** ke konteks.
  `~/.xurl/keys.yml` berisi kunci privat XChat — aturan no-read paling ketat.
- Jangan memakai `--pin` inline; jangan minta user menempel token/kredensial di chat.
- Jangan memakai `--verbose`/`-v` di sesi agen (membocorkan header auth).
- Jangan menjalankan `xurl token` (mencetak access token hidup) atau `xurl mcp` dari sesi.
- Jangan memakai flag sensitif: `--bearer-token`, `--consumer-key/secret`,
  `--access-token`, `--token-secret`, `--client-id/secret`.
- Posting/balasan/DM hanya setelah persetujuan eksplisit; jangan spam atau otomasi massal.
- Hormati ToS X; jangan menyamar sebagai orang lain.

## Kriteria selesai

- [ ] `xurl auth status` menunjukkan app/token dan `whoami` akun yang benar.
- [ ] Aksi baca/tulis berhasil dan diverifikasi dengan read-back ID/URL.
- [ ] Draf tulisan disetujui user sebelum dikirim (bila aksi tulis).
- [ ] Tidak ada kredensial yang masuk ke keluaran, log, atau chat.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://raw.githubusercontent.com/xdevplatform/xurl/main/SKILL.md — dibuka 2026-12-21
- https://github.com/xdevplatform/xurl/tree/main — dibuka 2026-12-21
- `references/secret-safety-mandatory.md`, `references/agent-workflow.md`, `references/command-details.md` (lokal)
