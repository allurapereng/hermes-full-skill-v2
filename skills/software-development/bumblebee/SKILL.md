---
name: bumblebee
description: "Use when scanning dev endpoints for package exposure."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [bumblebee, supply-chain, security, packages, scan]
triggers: ["run bumblebee scan", "scan developer endpoint packages", "check npm exposure catalog", "bumblebee baseline project deep"]
dependencies: ["Go >= 1.25 untuk build/install", "binary bumblebee", "roots yang diizinkan untuk dipindai"]
metadata:
  hermes:
    category: software-development
    related_skills: ["bumblebee", "supply-chain-security", "hx-dep-takeover-triage"]
---

# Bumblebee

## When to use

- Perlu menjawab "mesin developer mana yang punya paket/ekstensi versi rentan di metadata on-disk saat ini".
- Pengguna meminta pemindaian profil `baseline`, `project`, atau `deep` dengan Bumblebee.
- Respons insiden supply-chain: mencocokkan advisory/exposure catalog dengan inventaris paket lokal.
- **Bukan untuk:** remediasi/hapus paket otomatis (Bumblebee read-only), analisis runtime/EDR, atau memindai direktori tanpa izin pengguna.

## Alur

1. **Klarifikasi permintaan** — profile, roots, ecosystem (npm/pypi/go/...), dan batas waktu.
2. **Cek Go** — `go version`. Go >= 1.25 → lanjut. Go < 1.25 → beri tahu versi, jelaskan butuh 1.25+, berhenti sampai upgrade. Go tidak ada → jangan install otomatis; tampilkan instruksi platform lalu berhenti (macOS `brew install go`, Debian/Ubuntu tarball resmi `https://go.dev/dl/`, Fedora/RHEL `sudo dnf install golang`).
3. **Cek/install Bumblebee** — bila belum ada dan pengguna menyetujui revisi pinned:
   ```bash
   go install github.com/perplexityai/bumblebee/cmd/bumblebee@APPROVED_VERSION
   ```
4. **Jalankan scan** sesuai profile:
   - `baseline` — global package roots (default 5m).
   - `project` — folder dev tertentu seperti `~/code` (10m); tanya direktori.
   - `deep` — `--root` eksplisit, boleh `$HOME` untuk incident response (15m; ingatkan bisa lebih lama, tawarkan menaikkan batas).
   ```bash
   mkdir -p "$OUT"
   TS=$(date -u +%Y%m%dT%H%M%SZ)
   bumblebee scan --profile baseline --max-duration 5m \
     > "$OUT/bumblebee-baseline-$TS.ndjson" \
     2> "$OUT/bumblebee-baseline-$TS.log"
   ```
5. **Render laporan** Markdown dari NDJSON (pakai `scripts/render_report.py`), lalu ringkas temuan — terutama kecocokan exposure catalog — di jawaban.
6. **Laporkan** link absolut ke NDJSON dan Markdown; bila `.log` menunjukkan root terlewati/read error, sebutkan dan tautkan log.

## Perintah nyata

```bash
go version
bumblebee --help
bumblebee scan --profile project --roots ~/code --max-duration 10m \
  > "$OUT/bumblebee-project-$TS.ndjson" 2> "$OUT/bumblebee-project-$TS.log"
bumblebee scan --profile baseline --ecosystem npm,pypi \
  --max-duration 5m > "$OUT/bumblebee-baseline-$TS.ndjson"
python3 scripts/render_report.py "$OUT/bumblebee-baseline-$TS.ndjson"
```

Keluaran yang diharapkan:
- `bumblebee-<profile>-<UTC-timestamp>.ndjson` — record mentah.
- `bumblebee-<profile>-<UTC-timestamp>.report.md` — laporan Markdown.
- `bumblebee-<profile>-<UTC-timestamp>.log` — diagnostik.

## Jebakan

- Jangan pernah menjalankan `bumblebee` dengan `sudo`; alat ini memeriksa lingkungan developer pengguna saat ini, bukan seluruh sistem.
- Jangan install Go otomatis saat tidak ada; tampilkan instruksi dan berhenti.
- Jangan menyarankan patch, penghapusan, atau `npm uninstall` sebagai bagian skill; pengguna menjalankan remediasi sendiri setelah tahu terdampak.
- `deep` satu-satunya profile yang menerima root `$HOME` langsung; `project` butuh folder spesifik.
- Bumblebee read-only: tidak menjalankan package manager (`npm ls`, `pip show`) dan tidak membaca source file.
- Konfigurasi MCP dapat memuat env/kredensial; Bumblebee mem-parse untuk inventaris server tetapi tidak mengeluarkan nilainya — tetap jangan menempel isi konfigurasi ke laporan.
- Batas waktu habis bukan berarti bersih; cek log untuk root yang terlewati.

## Verifikasi

- `bumblebee --help` dan `go version` mengembalikan exit 0 dan versi yang memenuhi syarat.
- File NDJSON tidak kosong (minimal satu record valid per baris) dan laporan Markdown terbentuk.
- Cocokkan minimal satu record dengan lockfile/manifest nyata di root yang dipindai.
- Uji negatif: root yang tidak ada atau profile tak dikenal harus menghasilkan error jelas, bukan scan kosong yang dilaporkan "bersih".

## Rujukan

- references/asli.md
- scripts/render_report.py

## Sumber

- https://github.com/perplexityai/bumblebee — repo resmi, read-only inventory collector.
- https://github.com/perplexityai/bumblebee/blob/main/README.md — install Go 1.25+, profil scan, cakupan ecosystem.
- https://github.com/perplexityai/bumblebee/releases — versi rilis untuk pinning.
- https://github.com/perplexityai/bumblebee/blob/main/threat_intel/README.md — format exposure catalog dan contoh campaign.
