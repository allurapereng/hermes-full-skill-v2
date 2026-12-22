---
name: dora-metrics
description: "Use when measuring DORA delivery metrics from git."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [dora, delivery, deployment-frequency, lead-time, mttr, metrics]
triggers:
  - "menghitung deployment frequency, lead time, change failure rate, MTTR"
  - "menilai level DORA tim dari riwayat git dan catatan deploy"
  - "menerangkan kenapa deploy gagal bulan ini dan pola penyebabnya"
  - "membuat gate DORA di CI dengan perintah deterministik"
metadata:
  hermes:
    category: software-development
---
# DORA Metrics

## When to Use

- The user asks for DORA metrics, delivery metrics, deployment frequency, lead time, change failure rate, MTTR or recovery time.
- The user asks "how are we doing on delivery?" or "why did our deploys fail this month?"
- The user wants a DORA check in CI — butuh perintah deterministik (skrip opsional).
- Butuh penilaian level (default: high) dari data repo sendiri, bukan survei.

- Bukan untuk: penanganan insiden live (pakai skill incident-response), retrospektif organisasi (pakai `crossframe-org`), atau laporan kecepatan tim berbasis story point (bukan DORA).

## Prasyarat

- Git repo dengan riwayat penuh (`git fetch --unshallow` bila shallow).
- Satu sumber catatan deploy, read-only:
  - GitHub Actions: `gh` CLI terautentikasi (`gh auth status`).
  - AWS Amplify: `aws` CLI dengan akses baca aplikasi.
  - Release tags: tanpa alat tambahan.
  - Lainnya (Jenkins, Argo CD, Vercel, spreadsheet): user mengekspor daftar deploy dengan id, status, start, end, dan commit SHA opsional.
- Semua perintah di sini hanya membaca; tidak menulis, push, atau deploy.

## Alur kerja

1. **Tentukan input**: pilih satu sumber deploy (Actions/Amplify/tags/ekspor) dan pastikan histori git penuh.
2. **Ambil catatan deploy** dengan `gh run list` / `aws amplify list-jobs` / `git for-each-ref` / file ekspor.
3. **Klasifikasi tiap record**: run gagal sebelum deploy = *pipeline health* (bukan change failure); deploy sukses yang perlu hotfix = change failure; deploy perbaikan setelahnya = rework.
4. **Atribusikan commit**: `git rev-list <sha deploy sukses sebelumnya>..<sha deploy ini>`; bila tanpa SHA, cocokkan waktu dan catat keterbatasannya.
5. **Hitung lima metrik**: deployment frequency, lead time for changes, change failure rate, failed deployment recovery time (MTTR), deployment rework rate.
6. **Verifikasi & laporkan**: tabel lima nilai + level, metrik yang memenuhi target, daftar change failure satu baris (live, fix, recovery), kegagalan pipeline terpisah, 1-3 perbaikan yang tertaut ke angka.

## Perintah nyata

```sh
# GitHub Actions: satu workflow deploy di branch produksi
gh run list --workflow deploy.yml --branch main --limit 200 \
  --json databaseId,conclusion,createdAt,updatedAt,headSha

# AWS Amplify
aws amplify list-jobs --app-id <appId> --branch-name main --max-items 200

# Release tags sebagai deploy
git for-each-ref refs/tags --sort=creatordate \
  --format='%(refname:short) %(creatordate:iso-strict) %(objectname)'
```

```sh
git fetch --unshallow 2>/dev/null || true
git log --since="45 days ago" --format='%H%x09%aI%x09%s'
git rev-list --count <prev-success-sha>..<this-sha>
```

```sh
# ringkas run sukses/gagal per bulan dengan jq
gh run list --workflow deploy.yml --branch main --limit 200 \
  --json conclusion,createdAt --jq 'group_by(.createdAt[0:7]) | map({bulan: .[0].createdAt[0:7], total: length, sukses: map(select(.conclusion=="success"))|length})'
```

## Definisi & klasifikasi

- **Deployment frequency**: jumlah deploy sukses ke produksi / periode.
- **Lead time for changes**: waktu dari commit hingga deploy sukses yang membawanya.
- **Change failure rate**: deploy sukses yang menyebabkan degradasi/butuh hotfix ÷ deploy sukses.
- **Failed deployment recovery time (MTTR)**: waktu dari kegagalan produksi hingga pulih.
- **Deployment rework rate**: deploy perbaikan ÷ total deploy.
- Run 42 gagal sebelum deploy → produksi masih menjalankan run 41; masuk *pipeline health*, bukan change failure rate. Run 43 sukses dan change failure; run 44 sukses dan rework.

Contoh klasifikasi:

```
run 41  2026-03-02 10:00  success  sha a1   feat: add search
run 42  2026-03-02 14:00  failure  sha b2   feat: add filters   <- tests failed, deploy never ran
run 43  2026-03-02 14:30  success  sha c3   feat: add filters (tests fixed)
run 44  2026-03-02 16:00  success  sha d4   fix: filters crash on empty query
```

## Jebakan

- Run gagal yang tidak pernah men-deploy bukan change failure; mencampurnya menggelembungkan CFR.
- Pencocokan commit berbasis waktu bisa salah atribusi bila beberapa deploy berdekatan — utamakan SHA.
- Hotfix manual di server (di luar pipeline) tidak terlihat oleh metode ini; sebutkan keterbatasan itu.
- Shallow clone membuat lead time dan atribusi salah; `--unshallow` dulu.
- Workflow deploy berbeda nama/cabang → angka salah; konfirmasi satu workflow produksi.
- Periode bisa berbeda antar metrik; tetapkan jendela (mis. 30/90 hari) dan tulis di laporan.
- Jangan mengklaim level tanpa tabel DORA 2024 yang berlaku; `references/benchmarks.md` menyimpan ambang.

## Verifikasi

- Jalankan `gh run list`/`aws` 2×; jumlah record dalam jendela yang sama sama.
- Jumlah deploy sukses = total run − gagal; cocokkan dengan hitungan `jq`.
- Tiap change failure punya baris: kapan live, apa yang memperbaiki, lama recovery.
- Uji satu record gagal: harus masuk pipeline health, bukan CFR.

## Rujukan

- references/benchmarks.md
- references/asli.md

## Sumber

- https://dora.dev/guides/dora-metrics/
- https://dora.dev/guides/dora-metrics-four-keys/
- https://github.com/abhishekpathakk/dora-metrics-skill
- https://cloud.google.com/blog/products/devops-sre/using-the-four-keys-to-measure-your-devops-performance
