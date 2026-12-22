---
name: youtube-notetaker
description: "Use when turning YouTube talks into slide notes."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# YouTube Notetaker

Ubah satu talk YouTube menjadi satu file markdown di library lokal: slide snapshot
pada timestamp-nya, transkrip lengkap ber-timestamp, dan catatan yang bisa diedit.
Library markdown adalah **single source of truth**; artifact HTML hanya shell tipis
yang fetch dari server dan menulis catatan kembali. Tidak ada database, tidak ada cloud.

## When to Use

- Meringkas talk/konferensi YouTube menjadi catatan berslide (bukan sekadar transkrip).
- Membangun atau menambah video ke library `~/video-deepdives/`, atau menjalankan viewer lokalnya.
- Debug server library (`serve.py`), backfill slide/transkrip, atau PATCH catatan slide.
- Bukan untuk: sekadar mengambil transkrip YouTube (pakai `yt-dlp --write-auto-subs` atau skill `youtube-summarizer`); bukan untuk mengunduh video berhak cipta tanpa izin; bukan pemutar video umum.

## Alur kerja (8 langkah)

Semua helper ada di `scripts/`. `setup.sh` membuat direktori scratch privat yang tidak
terprediksi; salin path `SCRATCH` yang dicetak ke shell variable, lalu salin aset final ke library.
Set `VIDEO_LIBRARY_DIR` sekali per shell (default `~/video-deepdives/`).

1. **Resolve id + cek embed.** `bash scripts/setup.sh "<youtube_url_or_id>"` → cetak `YTID` 11 char,
   scratch dir, target library, dan status embed (oembed 200 = boleh; 401 = diblokir, artifact
   otomatis jadi link "open at this moment on YouTube").
2. **Download video + subtitle.** `bash scripts/download.sh "<YTID>" "$SCRATCH"` — `yt-dlp` ambil
   video ≤720p (cukup untuk frame slide) + subtitle terbaik (manual, fallback auto-caption) `.vtt`.
3. **Deteksi kandidat slide.** `bash scripts/detect_slides.sh "$SCRATCH/video.mp4" "$SCRATCH"` —
   ffmpeg scene detection `select='gt(scene,0.3)'` → `scene_times.txt`. Turunkan ke 0.2 untuk deck
   halus, naikkan 0.4 untuk video ramai.
4. **Contact sheet + kurasi manual.** `python3 scripts/contact_sheet.py "$SCRATCH/video.mp4" "$SCRATCH/scene_times.txt" "$SCRATCH/contact.jpg"`
   lalu lihat `contact.jpg`. Simpan timestamp frame yang benar-benar slide ke `$SCRATCH/keep.txt`
   (satu per baris); buang talking-head, transisi, duplikat, frame blur. Biasanya 15–25 slide.
5. **Ekstrak slide terkurasi.** `python3 scripts/extract_slides.py <YTID> "$SCRATCH/video.mp4" "$SCRATCH/keep.txt" > "$SCRATCH/slides.json"`
   → JPEG 1280px ke `$VIDEO_LIBRARY_DIR/_media/<YTID>-slide-01.jpg` dst.; stdout = scaffold
   `slides.json` (isi `title` dan `note`). Slide yang sama sering muncul beberapa kali (slide+kamera
   pembicara); pilih instance paling bersih dan cocokkan `t` dengan transkrip.
6. **Transkrip.** `python3 scripts/vtt_to_transcript.py "$SCRATCH"/*.vtt "$SCRATCH/transcript.txt"`
   — menghasilkan baris `[HH:MM:SS] text` yang sudah di-dedup (caption YouTube rolling mengulang teks).
7. **Tulis catatan + rakit markdown.**
   ```bash
   python3 scripts/write_library_item.py \
     --id <YTID> --title "Talk title" --speaker "Name, Role, Org" \
     --tags tag1,tag2,tag3 --slides "$SCRATCH/slides.json" \
     --transcript "$SCRATCH/transcript.txt"
   ```
   Tiap `note` 1–3 kalimat berbasis transkrip di timestamp itu (jangan mengarang).
8. **Serve + verifikasi (wajib).**
   ```bash
   python3 scripts/serve.py --dir "$VIDEO_LIBRARY_DIR" --port 8000 &
   bash scripts/verify.sh <YTID>     # default http://127.0.0.1:8000
   ```
   `verify.sh` curl daftar koleksi, item, gambar slide pertama, dan artifact; cek HTTP 200 dan id
   baru muncul di index. Buka `http://127.0.0.1:8000/#/<YTID>` untuk memastikan render.

## Bentuk file markdown

```markdown
---
id: RtywqDFBYnQ
title: Memory and dreaming for self-learning agents
youtube_id: RtywqDFBYnQ
speaker: Mahesh, Product Manager, Platform team at Anthropic
source_url: https://www.youtube.com/watch?v=RtywqDFBYnQ
slide_count: 19
created: '2026-05-25'
tags: [anthropic, memory, agents]
slides:
- idx: 1
  t: 55.7
  mmss: 00:55
  title: Agent primitives have evolved
  note: Satu sampai tiga kalimat yang didukung transkrip di timestamp ini.
  img: /api/video-deepdives/_media/RtywqDFBYnQ-slide-01.jpg
---
## Transcript
[00:00:08] Hello, everyone...
```

- `idx` boleh sparse; artifact mengurutkan slide berdasarkan `t`, bukan idx.
- `img` selalu URL `/api/video-deepdives/_media/<file>` (disajikan `serve.py`), bukan base64.
- `PATCH /api/video-deepdives/<id>` dengan `{fields:{slides:[...]}}` menulis seluruh array `slides`
  balik; butuh `VIDEO_LIBRARY_WRITE_TOKEN` di server + token sama di viewer (default read-only).

## Jebakan

- **Image collisions:** selalu namespace media `<YTID>-slide-NN.jpg`; jangan pakai `slide-NN.jpg` polos.
- **Jangan sentuh video lain** saat menambah satu video; tiap video file independen.
- **Embed disabled (oembed 401):** bukan bug; beri tahu user dan pakai link YouTube.
- **Auto-caption noise:** jangan dump VTT mentah ke body; pakai `vtt_to_transcript.py`.
- **Server tidak melihat video baru:** pastikan `.md` langsung di `--dir` (bukan subfolder) dan namanya `<YTID>.md`.
- **VTT helper**: ia membatasi input/output ke cwd — jalankan setelah `cd` ke scratch dan pilih satu file VTT eksplisit (wildcard bisa cocok banyak file).
- Jangan pakai em dash (—) atau panah (→) di catatan/judul; viewer memakai pemisah itu.
- Jangan ekspos server pengembangan ini ke jaringan; library berisi transkrip/catatan privat.

## Rujukan

- references/asli.md
- scripts/contact_sheet.py
- scripts/detect_slides.sh
- scripts/download.sh
- scripts/extract_slides.py
- scripts/scratch_safety.sh
- scripts/serve.py
- scripts/setup.sh
- scripts/verify.sh
- scripts/vtt_to_transcript.py
- scripts/write_library_item.py
- reference/artifact.html

## Verifikasi

- Jalankan `scripts/contact_sheet.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/dair-ai/dair-academy-plugins
- https://github.com/yt-dlp/yt-dlp
- https://ffmpeg.org/ffmpeg-filters.html
- https://developers.google.com/youtube/player_parameters
