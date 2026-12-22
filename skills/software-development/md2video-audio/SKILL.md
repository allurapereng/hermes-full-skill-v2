---
name: md2video-audio
description: "Use when Markdown becomes Marp slides with narration."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Md2video audio

Mengubah satu dokumen Markdown menjadi video presentasi bernarasi: Markdown →
slide Marp → narasi Edge-TTS → MP4. Skill ini hanya memuat dokumentasi alur;
runtime eksternalnya (`md2video-audio-skill`, Marp, edge-tts) tidak dibundel di sini.

## When to Use

- Use when converting Markdown tutorials, reports, or presentations into narrated videos.
- Use when creating presentation-style videos (slides + voice over) from an existing `.md`.
- Use when the user asks for Markdown-to-video, narrated slides, or audio-video generation.
- Bukan untuk: editing video/timeline umum (pakai pipeline video lain), membuat animasi
  murni tanpa narasi, atau transkrip audio panjang menjadi teks (pakai `audio-transcriber`).
  Bukan juga untuk mengubah dokumen Word/PDF tanpa langkah konversi ke Markdown dulu.

## Alur kerja

1. **Check Environment** — pastikan runtime tersedia sebelum menjalankan apa pun:
   Python ≥ 3.8, `ffmpeg`, Node/Marp, dan `edge-tts`. Bila runtime tidak ada,
   **berhenti sebelum eksekusi** dan laporkan apa yang kurang; jangan pasang
   dependensi diam-diam.
2. **Prepare the Markdown** — rapikan heading, pecah slide dengan `---`, pisahkan
   tabel/kode besar yang berisiko overflow. Jangan menimpa dokumen sumber.
3. **Generate Presentation Markdown** — hasilkan slide Marp; pilih tema Marp saat
   diminta. Jumlah slide presentasi dan narasi harus sinkron.
4. **Generate Narration** — satu segmen narasi per slide, bahasa dan suara sesuai
   permintaan; simpan sebagai audio per slide.
5. **Generate Video** — render slide ke gambar/video, gabungkan dengan narasi
   per slide, ekspor MP4.
6. **Fallback** — bila Edge-TTS gagal (jaringan/policy), laporkan dan tawarkan
   TTS lain; jangan mengklaim video jadi tanpa file keluaran.

## Perintah nyata

```bash
# pasang skill upstream (runtime eksternal, tidak dibundel)
npx skills add 70v-Yoyo/md2video-audio-skill
pip install md2video-audio-skill           # distribusi PyPI 1.2.2

# pemanggilan upstream
/md2video-audio your-presentation.md

# cek prasyarat sebelum jalan
python3 --version && ffmpeg -version | head -1
edge-tts --list-voices | head -5           # butuh pip install edge-tts

# antarmuka historis yang dirujuk skill asal (tidak dibundel di sini)
python3 ai-2md2marp2av.py presentation.md narration.md
python3 md2marp2av.py
python3 md2video.py
```

Bila memakai TTS langsung tanpa pipeline upstream:

```bash
edge-tts --voice id-ID-ArdiNeural --text "Halo, ini narasi slide."   --write-media narration.mp3 --write-subtitles narration.srt
```

## Aturan kerja

- `source_repo: 70v-Yoyo/md2video-audio-skill`; `source_type: community`.
- Separate slides with `---`; hilangkan slide kosong dari separator berlebih.
- Prevent content overflow: pecah tabel, blok kode, atau bagian yang panjang.
- Minta pengguna memilih tema Marp bila belum ditentukan.
- ✅ Pertahankan file Markdown asli; ✅ jaga jumlah slide presentasi = narasi.
- ❌ Jangan menimpa dokumen sumber; ❌ jangan pasang/hapus dependensi tanpa konfirmasi.
- Runtime eksternal perlu direview terpisah; tidak ada script yang dibundel.
- Layout Markdown kompleks bisa butuh penyesuaian manual; ketersediaan Edge-TTS
  bergantung jaringan dan runtime lokal.
- Berhenti dan tanya bila file, izin, atau pilihan pengguna belum lengkap.

## Jebakan

- **Menganggap runtime ada**: di host tanpa `ffmpeg`/Marp, langkah render gagal di
  tengah; cek dulu dan gagalkan cepat.
- **Slide dan narasi tidak sinkron**: satu slide tanpa narasi menghasilkan video
  bisu atau audio bergeser; hitung ulang jumlah segmen sebelum render.
- **Tabel lebar**: Marp memotong konten; pecah menjadi dua slide.
- **Edge-TTS diblokir jaringan**: jangan retry tanpa batas; catat kegagalan dan
  tawarkan voice/TTS alternatif.
- **Memakai suara Inggris untuk teks Indonesia**: pilih voice `id-ID-*`
  (atau sesuai bahasa) dan uji satu kalimat dulu.
- **Menimpa `.md` sumber**: selalu tulis ke direktori keluaran terpisah.

## Verifikasi

- `ffprobe -v error -show_entries format=duration -of csv=p=0 out.mp4` menghasilkan
  durasi > 0 dan durasi kira-kira sama dengan total audio narasi.
- `ls slides/*.png | wc -l` sama dengan jumlah segmen narasi.
- Jalankan ulang alur pada satu Markdown 2 slide; hasil harus konsisten.
- Uji satu masukan sengaja salah (file tidak ada); harus gagal dengan pesan jelas.
- Klaim selesai hanya setelah file MP4 diperiksa, bukan setelah perintah dijalankan.

## Rujukan

- references/asli.md

## Sumber

- https://pypi.org/project/md2video-audio-skill — distribusi dan README upstream.
- https://github.com/70v-Yoyo/md2video-audio-skill — repo sumber, skrip, dan lisensi.
- https://marp.app/docs — sintaks Marp/CommonMark dan aturan separator slide.
- https://github.com/rany2/edge-tts — CLI/TTS yang dipakai untuk narasi.
