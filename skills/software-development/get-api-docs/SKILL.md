---
name: get-api-docs
description: 'Use when you need current API docs before coding.'
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [docs, api, cli, chub, research, coding]
triggers: ["get API docs", "chub", "current library docs", "search docs before coding", "versi API terbaru"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Get API Docs via chub

Ambil dokumentasi library/API dengan CLI `chub` alih-alih menebak dari data latih. Hasilnya versi
yang berlaku sekarang; setelah selesai, simpan catatan gotcha agar sesi berikutnya lebih pintar.

## When to use

- Sebelum menulis kode terhadap SDK/API yang bergerak cepat (OpenAI, Stripe, Anthropic, framework web).
- Ragu bentuk parameter, nama method, atau perilaku versi terbaru.
- Perlu membandingkan varian bahasa (`--lang py|js|ts`) atau versi (`--version`).
- Menemukan gotcha yang tidak ada di dokumen (butuh `chub annotate`).

- Bukan untuk: dokumentasi internal repo yang tidak ada di registry (baca kode/README langsung);
  riset ilmiah (`arxiv`, `deep-research`); memasang paket atau menjalankan kode contoh tanpa izin.

## Alur kerja

1. Pastikan `chub` ada: `chub --help`. Bila tidak ada: `npm install -g @aisuite/chub`.
2. Cari: `chub search "<keywords>" --json`; pilih `id` `<author>/<name>` terbaik (mis. `stripe/api`).
   `chub search` tanpa kata kunci menampilkan semua.
3. Ambil: `chub get <id> --lang py` (atau `js`/`ts`); simpan `-o docs.md` bila panjang; bisa beberapa id sekaligus.
4. Baca dan tulis kode sesuai isi dokumen — jangan andalkan ingatan.
5. Simpan temuan: `chub annotate <id> "..."`; lihat dengan `chub annotate --list`.
6. Beri umpan balik kualitas doc: `chub feedback <id> up|down` (tanpa secret/kode privat).
7. Bila instruksi `chub --help` berbeda dari skill ini, ikuti `--help` (paling baru).

## Perintah nyata

```bash
command -v chub || npm install -g @aisuite/chub
chub --help
chub search "stripe payments" --json
chub get stripe/api --lang py -o docs.md
chub get openai/chat anthropic/sdk --lang py
chub annotate stripe/api "Webhook verification requires raw body — do not parse before verifying"
chub annotate --list
chub feedback stripe/api up
```

## Jebakan

- **Lupa `--lang`** → bila doc punya beberapa bahasa, chub meminta pilihan; sebutkan dan ulangi.
- **Id karangan** — id selalu `<author>/<name>`; konfirmasi dari `chub search` sebelum `get`.
- **Keyword terlalu sempit** → coba istilah lebih umum; cek `chub list`.
- **Anotasi** lokal dan persisten; jangan menaruh secret di dalamnya.
- **Feedback** tidak boleh memuat secret, source code, arsitektur privat, atau data pribadi.
- Jangan salah menganggap `chub --help` kalah oleh skill: output CLI yang berlaku.
- Jangan menyalin API shape dari memori setelah docs diambil; ikuti dokumen.

## Verifikasi

- `chub search "<kw>" --json` → JSON valid dan memuat id yang dipakai (cek dengan `python3 -m json.tool`).
- `chub get <id> --lang py` → exit 0, isi doc tampil/tersimpan.
- `chub annotate --list` menampilkan anotasi yang baru disimpan; jalankan 2× hasil konsisten.
- Uji negatif: `chub get id/tidak-ada` harus gagal jelas, bukan sukses palsu.

## Sumber

- https://chub.nrl.ai/guide/getting-started
- https://chub.nrl.ai/reference/cli.html
- https://github.com/nrl-ai/chub
- https://github.com/andrewyng/context-hub
