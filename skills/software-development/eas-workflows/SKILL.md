---
name: eas-workflows
description: 'Use when authoring or validating Expo EAS workflow YAML.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Eas workflows

## When to use

- Menulis atau memperbaiki `.eas/workflows/*.yml` untuk aplikasi Expo.
- Memeriksa trigger `on`, dependensi `needs`/`after`, ekspresi, atau parameter pre-packaged job.
- Memvalidasi workflow tanpa menjalankan build atau submit.

- Bukan untuk: menjalankan build/submit EAS berbiaya nyata, atau mengubah `eas.json`/app config di luar workflow.

## Alur kerja

1. Tentukan lokasi file `.eas/workflows/<name>.yml`.
2. Ambil schema dan docs resmi dulu, jangan mengandalkan ingatan:
3. Susun YAML: `name`, `on` (opsional), `jobs` (wajib), opsional `defaults`; tiap job memakai `type` yang ada di schema.
4. Pastikan referensi `needs`/`after` menunjuk job yang ada; ekspresi `${{ ... }}` memakai context valid (context `run_name` berbeda dari job).
5. Perhatikan batas panjang `if`; sederhanakan string panjang.
6. Validasi dengan EAS CLI: `eas workflow:validate <file> --non-interactive`.
7. Bila gagal, baca pesan schema dan perbaiki field yang disebut; jangan menambah job untuk menutupi error.
8. Laporkan hasil; jangan menyarankan `eas workflow:run` tanpa persetujuan biaya.

## Perintah kunci

```
node "${CLAUDE_SKILL_DIR}/scripts/fetch.js" 'https://api.expo.dev/v2/workflows/schema'
node scripts/fetch.js 'https://api.expo.dev/v2/workflows/schema'
node scripts/fetch.js 'https://raw.githubusercontent.com/expo/expo/refs/heads/main/docs/pages/eas/workflows/syntax.mdx'
./node_modules/.bin/eas workflow:validate '.eas/workflows/development-android.yml' --non-interactive
```

## Jebakan

- Schema mewajibkan `jobs`; `on` opsional dan tidak wajib ada.
- `run_name` punya context berbeda dari job context; ekspresi yang sama bisa tidak valid.
- Jangan pakai literal `${CLAUDE_SKILL_DIR}` bila host tidak menyubstitusinya; jalankan dari direktori skill (`node scripts/fetch.js`).
- `fetch.js` hanya menerima tiga URL eksak, menolak redirect, deadline 10 detik, batas 1 MiB, cache 15 menit.
- Harga/kuota EAS berubah; cek https://expo.dev/pricing sebelum menyarankan run.

## Verifikasi

- Jalankan `scripts/fetch.js` pada satu URL, cek exit code 0 dan JSON/MDX nyata.
- `eas workflow:validate` pada satu file sah dan satu file salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran validator diperiksa.

## Sumber

- https://api.expo.dev/v2/workflows/schema
- https://docs.expo.dev/eas/workflows/get-started/
- https://docs.expo.dev/eas/workflows/syntax/
- https://github.com/expo/expo/tree/main/docs/pages/eas/workflows
