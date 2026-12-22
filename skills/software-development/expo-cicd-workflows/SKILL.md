---
name: expo-cicd-workflows
description: "Write and validate Expo EAS workflow YAML files."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [expo, eas, workflows, ci, yaml, schema, validation]
triggers:
  - menulis atau mengubah file .eas/workflows/*.yml
  - workflow EAS gagal validasi atau job saling bergantung salah
  - perlu memeriksa jenis job, parameter, dan enum yang didukung skema
dependencies:
  - Node.js 20+ dan npm
  - dependensi scripts/ (ajv, ajv-formats, js-yaml) lewat npm install --prefix scripts
  - akses ke https://api.expo.dev/v2/workflows/schema
metadata:
  hermes:
    category: software-development
    tags: [expo, eas, workflows, ci, yaml]
    related_skills: [expo-deployment, eas-workflows, ci-cd-and-automation]
---

# Expo CI/CD workflows — menulis dan memvalidasi YAML EAS

Workflow EAS adalah file YAML di `.eas/workflows/` (sejajar `eas.json`), berisi
`name`, `on`, `jobs`, opsional `defaults`/`concurrency`. Skema resmi adalah
sumber kebenaran; validasi dengan skrip lokal sebelum push.

## When to use

- Membuat workflow baru untuk build/submit/test otomatis di EAS.
- Workflow yang ada ditolak validasi atau job `needs`/`after` tidak konsisten.
- Perlu tahu jenis job pre-packaged, parameter wajib, atau enum runner/VM.
- Menyiapkan trigger push/PR/workflow_dispatch dan ekspresi `github.*`/`inputs.*`.

**Bukan untuk:** men-deploy aplikasi Expo secara manual (pakai `expo-deployment`);
CI umum di GitHub Actions/GitLab (pakai `ci-cd-and-automation`); mengubah skema
resmi Expo.

## Langkah kerja

1. Pastikan file ada di `.eas/workflows/*.yml` atau `.yaml`; ukuran ≤ 16 KiB.
2. Ambil skema resmi dan dokumen sintaks dengan skrip fetch (cache 15 menit):
   JSON Schema `https://api.expo.dev/v2/workflows/schema`, sintaks dan
   pre-packaged jobs dari repo Expo.
3. Tulis struktur: `name`, minimal satu trigger `on`, `jobs` dengan `name`/`type`/parameter; definisikan `needs`/`after` bila berurutan.
4. Validasi: pastikan `node_modules` skrip ada (ajv), lalu jalankan `validate.js` pada file. Perbaiki semua error path.
5. Periksa referensi job (`needs`/`after` harus ada), ekspresi (`github.*`, `inputs.*`), dan batas panjang `if` sesuai skema.
6. Uji dengan satu file valid dan satu file sengaja salah; keduanya harus memberi status berbeda (0 vs 1).

## Contoh

```bash
# Dependensi skrip (sekali)
[ -d "<skill-dir>/scripts/node_modules" ] || npm install --prefix <skill-dir>/scripts

# Ambil sumber resmi
node <skill-dir>/scripts/fetch.js https://api.expo.dev/v2/workflows/schema

# Validasi (ambil skema dari cache/HTTP)
node <skill-dir>/scripts/validate.js .eas/workflows/build.yml
```

```yaml
name: Build and submit
on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      profile:
        type: string
        default: production
jobs:
  build_ios:
    type: build
    params:
      platform: ios
      profile: ${{ inputs.profile || 'production' }}
  submit_ios:
    needs: [build_ios]
    type: submit
    params:
      build_id: ${{ needs.build_ios.outputs.build_id }}
```

## Edge case

- **`ajv` tidak ditemukan**: `ERR_MODULE_NOT_FOUND` → jalankan `npm install --prefix scripts`; jangan mengedit skrip untuk melewati validasi.
- **File > 16 KiB**: pecah menjadi beberapa workflow; skema menolak file besar.
- **`needs`/`after` menunjuk job hilang**: validator memberi error path; perbaiki nama, jangan menghapus validasi.
- **Skema gagal diambil**: `fetch.js` gagal jaringan → periksa URL/koneksi; cache lama bisa dipakai sampai TTL habis.
- **Ekspresi**: konteks hanya yang valid (`github.*`, `inputs.*`, `needs.*.outputs`); ekspresi salah tidak tertangkap sebagai YAML valid tetapi ditolak skema.
- **`if` terlalu panjang**: patuhi batas panjang skema.
- **`on` kosong**: minimal satu trigger wajib.

## Guardrail

- Skema resmi wajib diambil/dicache; jangan mengandalkan ingatan tentang jenis job.
- Jangan menonaktifkan pemeriksaan skema atau meng-hardcode daftar job yang bisa basi.
- Jangan mengklaim workflow valid tanpa keluaran `validate.js` (✓) atau status exit yang dilihat.
- Jangan menaruh secret di YAML; gunakan environment variable/secret EAS.

## Kriteria selesai

- `validate.js` mencetak ✓ untuk file target dan exit 0; file uji salah menghasilkan exit 1.
- Struktur/trigger/job dirujuk ke skema resmi yang diambil di sesi ini.
- Perubahan file dan hasil validasi dilaporkan dengan perintah persis.

## Sumber

- https://docs.expo.dev/eas/workflows/syntax/
- https://docs.expo.dev/eas/workflows/pre-packaged-jobs/
- https://raw.githubusercontent.com/expo/expo/refs/heads/main/docs/pages/eas/workflows/syntax.mdx

## Referensi lokal

`references/asli.md`, `scripts/fetch.js`, `scripts/validate.js`, `scripts/package.json`.
