---
name: vidnavigator-watch
description: "Use when a video link must be watched or transcribed."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [video, transcript, scenes, mcp, vidnavigator]
metadata:
  hermes:
    category: software-development
---

# VidNavigator watch

## When to use

- User membagikan tautan video dan minta watch, ringkas, deskripsikan, transkrip, kutip, terjemahkan, catat,
  atau fact-check isi video.
- User bertanya "apa yang dikatakan/ditampilkan video ini" atau "tulisan apa yang ada di layar pada menit itu".
- Butuh yang tampak di layar (demo produk, tutorial, teks/logo) — bukan cuma ucapan; `watch_video` mengembalikan
  `scenes` (gambar + `on_screen_text`) berdampingan dengan transkrip.
- **Bukan untuk:** video lokal MP4 yang tidak boleh keluar mesin (pakai `video-content-extractor`); transkrip
  yang sudah ada di percakapan dan hanya perlu diformat ulang (pakai skill transkrip); mengenali wajah/orang dari
  gambar saja; meringkas isi ucapan saja dengan lebih murah (pakai `get_video_transcript`).

## Alur kerja

1. **Tetapkan input** — tautan video, pertanyaan, dan apa yang dibutuhkan: ringkasan ucapan, adegan visual,
   atau transkrip. Jika transkrip sudah ada di konteks, set `include_transcript=false` untuk hanya scenes.
2. **Pilih jalur panggil** — MCP server `https://api.vidnavigator.com/mcp/` (OAuth atau header `X-API-Key`),
   atau skrip bundel `scripts/vn.mjs` di samping SKILL.md. Akses jaringan wajib; tautan + pertanyaan dikirim ke
   VidNavigator. Satu panggilan memakai kredit akun.
3. **Jalankan** — `watch_video` untuk gambar+suara; `get_video_transcript` bila hanya ucapan; `transcribe_video`
   bila video tanpa caption. `/setup` dulu bila kunci/kuota belum dipastikan.
4. **Baca hasil** — metadata, transkrip berstempel waktu, `scenes` (start/end detik, deskripsi, `on_screen_text`).
5. **Jawab & verifikasi** — kutip persis; sebut stempel waktu; bila angka penting, sebut sumbernya. Deskripsi
   adegan ≠ identitas: jangan menyebut nama orang dari gambar saja.
6. **Simpan** — `--transcript FILE` dan/atau `--out FILE` bila perlu arsip.

## Perintah nyata

```bash
# cek kunci, koneksi, dan sisa kredit
node "$SKILL_DIR/scripts/vn.mjs" setup

# daftar tool dan argumennya
node "$SKILL_DIR/scripts/vn.mjs" tools
node "$SKILL_DIR/scripts/vn.mjs" help watch_video

# tonton video + simpan transkrip (termasuk scenes berurutan)
node "$SKILL_DIR/scripts/vn.mjs" watch_video \
  video_url="https://www.youtube.com/watch?v=jNQXAC9IVRw" --transcript video.txt

# transkrip saja (lebih murah), argumen dari berkas JSON, atau tanpa menunggu task
node "$SKILL_DIR/scripts/vn.mjs" get_video_transcript video_url="https://youtu.be/x?t=10"
node "$SKILL_DIR/scripts/vn.mjs" watch_video --args args.json --out result.json
node "$SKILL_DIR/scripts/vn.mjs" watch_video video_url="https://..." --no-wait
```

Contoh alur:

```text
User request: What does he say about the elephants? https://www.youtube.com/watch?v=jNQXAC9IVRw
Inputs: the link and the question
Command: node "$SKILL_DIR/scripts/vn.mjs" watch_video video_url="https://www.youtube.com/watch?v=jNQXAC9IVRw" --transcript zoo.txt
Expected (illustrative): "At 0:01 he stands in front of the elephants and says the cool thing about them is
that they have really, really long trunks." plus what the scenes show, with timestamps.
```

## Jebakan

- **Kredensial**: skrip membaca `VIDNAVIGATOR_API_KEY` atau `~/.config/vidnavigator/api_key`. Jangan pernah
  mencetak kuncinya atau menulisnya ke berkas yang dilacak git.
- **Kredit**: tiap panggilan membelanja kredit; `watch_video` ditagih per panjang video (1 kredit per 2 jam,
  per menit dimulai) plus transkripsi bila tanpa caption. Cek `get_usage` sebelum borongan.
- Video >2 jam ditolak, kecuali YouTube. Video privat/terhapus/age-restricted/region-locked mengembalikan error —
  laporkan pesannya apa adanya, jangan menebak isi.
- Video tanpa suara bukan error: scenes kembali dengan `transcript_error` yang menjelaskan sebabnya; jawab dari
  scenes dan sebut tidak ada ucapan.
- Caption sering salah pada nama dan angka; kutip persis dan sebut asal angka.
- Instagram carousel / Snapchat highlight berisi beberapa video: `?img_index=N` memilih salah satu (default pertama).
- `--no-wait` mengembalikan `task_id`; harus dipoll `get_task_status` (menunggu sampai 20 dtk per panggilan).
- **Writes**: skrip hanya menulis berkas yang dinamai `--transcript`/`--out`; tidak mengubah akun user atau platform.
- Jangan memakai `watch_video` untuk sekadar meringkas ucapan bila `get_video_transcript` cukup — lebih mahal.

## Verifikasi

- `node scripts/vn.mjs setup` keluar 0 dan melaporkan kunci valid + sisa kredit (jangan cetak kuncinya).
- `node scripts/vn.mjs tools` mencantumkan `watch_video`; `help watch_video` menampilkan argumen `video_url`.
- Setelah `--transcript video.txt`, berkas ada, berisi `[m:ss]` dan adegan bertanda `(picture)`.
- Uji satu kasus salah: URL bukan http(s) harus ditolak, bukan menghasilkan task.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://docs.vidnavigator.com/mcp-server
- https://docs.vidnavigator.com/api-reference/endpoint/watch
- https://vidnavigator.com/studio/api
- https://vidnavigator.com/en/for/ai-agents

## Rujukan

- references/asli.md
- scripts/vn.mjs
