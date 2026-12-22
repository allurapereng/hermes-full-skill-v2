---
name: karpathy-guidelines
description: "Use when LLM coding needs surgical, verified changes."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: ok-skills
tags: [coding, discipline, minimalism, verification, llm]
triggers: ["before writing code for this task", "keep this change minimal and surgical", "stop guessing and state assumptions", "turning a request into verifiable goals", "coding agent keeps over-engineering"]
metadata:
  hermes:
    category: software-development
---

# Karpathy Guidelines

Behavioral guidelines to reduce common LLM coding mistakes, derived from
[Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding
pitfalls. **Tradeoff:** these guidelines bias toward caution over speed. For trivial tasks, use
judgment.

## When to use

- Sebelum mulai implementasi: butuh aturan disiplin agar perubahan tidak melebar dan bisa diverifikasi.
- Saat agent cenderung menebak, menambah abstraksi, atau "merapikan" kode di luar permintaan.
- Saat permintaan ambigu dan lebih baik menyebut asumsi/tradeoff lebih dulu.
- Bukan untuk: tugas sepele yang jelas (ganti typo, rename satu simbol); tugas riset/analisis tanpa
  perubahan kode; mendefinisikan arsitektur baru dari nol (pakai skill desain yang relevan).

## Alur kerja

1. **Nyatakan asumsi & pertanyaan** sebelum menyentuh kode. Bila ada beberapa tafsir, tulis semuanya.
2. **Tulis rencana pendek** dengan kriteria verifikasi per langkah:
   `1. [Step] → verify: [check]`.
3. **Implementasi minimum**: hanya yang diminta, tanpa fitur/abstraksi spekulatif.
4. **Bedah perubahan**: `git diff` — setiap baris harus bisa ditelusuri ke permintaan user.
5. **Verifikasi**: jalankan test/perintah nyata sampai kriteria terpenuhi; jika gagal, perbaiki.
6. **Laporkan** apa yang berubah, apa yang diverifikasi, dan apa yang masih terbuka.

## Prinsip

### 1. Think Before Coding
Jangan berasumsi. Jangan sembunyikan kebingungan. Tampilkan tradeoff.
- Sebut asumsi eksplisit; bertanya bila tidak pasti.
- Bila ada beberapa interpretasi, sajikan — jangan pilih diam-diam.
- Bila ada pendekatan lebih sederhana, katakan; push back bila perlu.
- Bila ada yang tidak jelas, berhenti dan sebutkan yang membingungkan.

### 2. Simplicity First
Kode minimum yang menyelesaikan masalah. Tidak ada yang spekulatif.
- Tidak ada fitur di luar permintaan; tidak ada abstraksi untuk kode sekali pakai.
- Tidak ada "fleksibilitas"/"konfigurabilitas" yang tidak diminta.
- Tidak ada error handling untuk skenario yang mustahil.
- 200 baris bisa jadi 50? Tulis ulang. Tanya: "Apakah senior engineer bilang ini rumit?"

### 3. Surgical Changes
Sentuh hanya yang wajib. Bersihkan hanya kotoran sendiri.
- Jangan "memperbaiki" kode/komentar/format di sekitar; jangan refactor yang tidak rusak.
- Ikuti gaya yang ada walau kamu akan menulis berbeda.
- Kode mati yang tidak terkait: sebutkan, jangan hapus.
- Hapus import/variabel/fungsi yang **perubahanmu** buat yatim; jangan hapus kode mati lama.
- Uji: setiap baris berubah harus mengarah langsung ke permintaan user.

### 4. Goal-Driven Execution
Definisikan kriteria sukses. Loop sampai terverifikasi.
- "Tambahkan validasi" → "Tulis test untuk input tidak valid, lalu buat lulus".
- "Perbaiki bug" → "Tulis test reproduksi, lalu buat lulus".
- "Refactor X" → "Pastikan test lulus sebelum dan sesudah".

## Perintah nyata

```sh
git status --short && git diff --stat          # seberapa luas perubahan
git diff -U2                                   # tiap baris bisa ditelusuri ke permintaan?
pytest -q                                       # atau perintah test repo ini
npm test -- --run                               # proyek Node
go test ./...                                   # proyek Go
```

## Jebakan

- Test "lulus" karena test tidak menjalankan kode yang diubah — pastikan test gagal dulu.
- Menambah parameter/opsi "untuk nanti" — itu spekulatif; hapus.
- Refactor sampingan membuat diff besar dan menutupi bug sebenarnya.
- Menyatakan selesai dari hasil tulis file, bukan dari keluaran test.
- Menyembunyikan asumsi di komentar alih-alih mengatakannya di jawaban.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- `git diff` hanya memuat perubahan yang diminta.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- [Karpathy — observations on LLM coding](https://x.com/karpathy/status/2015883857489522876)
- [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)
- [NVIDIA NeMo-Fabric — karpathy-guidelines](https://github.com/nvidia/nemo-fabric/blob/main/.agents/skills/karpathy-guidelines/SKILL.md)
