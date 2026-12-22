---
name: neuroskill-bci
description: "Use when reading live BCI state from NeuroSkill."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [bci, eeg, neuroskill, neurofeedback, cli, npx]
triggers:
  - "baca fokus/mood/stres dari NeuroSkill"
  - "npx neuroskill status / metrics / listen"
  - "label momen, umap dua sesi, timer fokus"
  - "NeuroSkill app + headband EXG"
dependencies: [Node.js 20+, npx, aplikasi desktop NeuroSkill berjalan, perangkat EXG/BCI terhubung]
metadata:
  hermes:
    category: health
---

# NeuroSkill BCI Integration

NeuroSkill adalah aplikasi desktop local-first (Tauri v2 + SvelteKit) untuk streaming EXG/BCI
real-time, neurofeedback, embedding saraf, perbandingan sesi, sleep staging, dan UMAP. CLI
`npx neuroskill` memanggil server lokal (HTTP/WebSocket). **Riset saja — bukan alat medis**;
tidak disetujui FDA/CE, tidak untuk diagnosis atau terapi.

## When to use

- User bertanya state kognitif/mood dari headband (fokus, relaksasi, beban, SNR).
- Perlu melabeli momen ("breakthrough", "mulai tugas baru") atau membandingkan dua sesi.
- Perlu streaming metrik real-time selama protokol, atau timer fokus/Pomodoro.
- Mendiagnosis `status` menggantung, device `disconnected`, skor 0, atau signal quality rendah.

**Bukan untuk:** diagnosis/terapi medis atau klaim kesehatan; membaca Apple Health/WHOOP
(`apple-healthkit`); data lab (`function-health`); tanpa perangkat + aplikasi berjalan.

## Prasyarat

1. Aplikasi NeuroSkill terpasang dan **berjalan** (CLI menghubungi app, bukan perangkat langsung).
2. Headband EXG terhubung (Bluetooth/LSL) dan elektroda berkontak baik.
3. Node.js 20+ (`npx`). Cek `npx neuroskill status`.
4. Untuk `listen`: koneksi WebSocket (tidak tersedia dengan `--http`).

```bash
npx neuroskill status            # device + koneksi + kualitas sinyal
npx neuroskill metrics --json    # snapshot metrik terakhir
```

## Perintah

| Tujuan | Perintah |
|---|---|
| State sekarang | `npx neuroskill status` · `npx neuroskill metrics --json` |
| Riwayat | `npx neuroskill search-labels` · `npx neuroskill interactive` |
| Label momen | `npx neuroskill label "breakthrough"` ( `--json` → `label_id` ) |
| Stream real-time | `npx neuroskill listen --seconds 30 --json` |
| Bandingkan sesi | `npx neuroskill umap --json` · `--a-start/--a-end/--b-start/--b-end` |
| Timer | `npx neuroskill timer --json` (Pomodoro 25/5, Deep Work 50/10, Short 15/5) |
| Kalibrasi | `npx neuroskill calibrate [--profile "Eyes Open"]` |
| Notifikasi OS | `npx neuroskill notify "Break Time" "fokus turun 20 menit"` |
| Passthrough | `npx neuroskill raw '{"command":"status"}' --json` |

## Labeling momen

```bash
npx neuroskill label "breakthrough"
npx neuroskill label "studying algorithms"
npx neuroskill label --json "focus block start"   # returns label_id
```

Auto-label saat: user melaporkan breakthrough/insight; mulai jenis tugas baru ("switching to
code review"); menyelesaikan protokol penting; user minta menandai momen; transisi state
mencolok (masuk/keluar flow). Label disimpan di database dan bisa dicari via `search-labels`
/ `interactive`.

## Real-time streaming

```bash
npx neuroskill listen --seconds 30 --json
npx neuroskill listen --seconds 5 --json | jq '[.[] | select(.event == "scores")]'
```

Stream event WebSocket (EXG, PPG, IMU, scores, labels) selama durasi yang diminta. Pakai untuk
monitoring kontinu atau mengamati perubahan metrik saat protokol.

## UMAP (perbandingan sesi)

```bash
npx neuroskill umap --json                      # auto: 2 sesi terakhir
npx neuroskill umap --a-start <UTC> --a-end <UTC> --b-start <UTC> --b-end <UTC> --json
```

Proyeksi 3D UMAP dari embedding ZUNA (GPU bila ada). `separation_score`: **>1.5** = state saraf
berbeda; **<0.5** = mirip. Bukan bukti klinis.

## Langkah kerja

1. `npx neuroskill status` — pastikan app hidup, device `connected`, signal quality ≥0.7.
2. Ambil baseline: `metrics --json` dua kali berjarak beberapa detik; nilai 0 terus = elektroda.
3. Jalankan tugas user (label, listen, umap, timer) dengan `--json`; simpan output bertimestamp.
4. Interpretasi hati-hati: sebut metrik + angka + kualitas sinyal; jangan mendiagnosis.
5. Verifikasi ulang: satu perintah pembanding (mis. `status`) sebelum melaporkan.

## Error handling

| Error | Penyebab | Perbaikan |
|---|---|---|
| `npx neuroskill status` menggantung | App NeuroSkill tidak jalan | Buka aplikasi desktop |
| `device.state: "disconnected"` | Perangkat tidak terhubung | Cek Bluetooth, baterai |
| Semua skor 0 | Kontak elektroda buruk | Reposisi headband, basahi elektroda |
| `signal_quality` < 0.7 | Elektroda longgar | Sesuaikan, bersihkan kontak |
| SNR < 3 dB | Sinyal bising | Kurangi gerakan kepala, cek lingkungan |
| `command not found: npx` | Node.js belum ada | Pasang Node.js 20+ |

## Edge case

- **Dua sesi terlalu mirip (`separation_score` <0.5)** → cek apakah tugas benar berbeda; jangan
  klaim "state berbeda" dari UMAP saja.
- **Label tanpa konteks** → sertakan apa yang sedang dikerjakan; label generik tidak berguna saat dicari.
- **`listen` dengan `--http`** → tidak didukung; pakai WebSocket/default.
- **Kalibrasi belum ada** → skor absolut tidak bisa dibandingkan antar sesi; kalibrasi dulu.
- **Sinyal bagus tapi skor aneh** → cek artefak gerakan (IMU) sebelum menyimpulkan.

## Guardrail

- Jangan menyajikan metrik BCI sebagai diagnosis, saran medis, atau klaim terapi.
- Jangan mengarang angka; kalau perintah gagal, laporkan error + perbaikannya.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- [ ] Status app + device + signal quality dicek dan dilaporkan.
- [ ] Perintah yang dipakai keluar `--json` valid; angka berasal dari output, bukan tebakan.
- [ ] Interpretasi menyebut kualitas sinyal dan batas riset.
- [ ] Tidak ada klaim medis.

## Sumber

- https://raw.githubusercontent.com/NeuroSkill-com/skill/main/README.md
- https://raw.githubusercontent.com/NeuroSkill-com/neuroloop/main/README.md

## Detail references
- `references/1-checking-current-state.md` — 1. Checking Current State
- `references/cli-reference-npx-neuroskill-command.md` — CLI Reference: `npx neuroskill <command>`
- `references/example-interactions.md`
- `references/3-historical-search.md`
- `references/10-suggesting-protocols.md`
- `references/4-session-comparison.md`
- `references/9-proactive-state-awareness.md`
- `references/prerequisites.md`
- `references/2-session-analysis.md`
- `references/5-sleep-data.md`
- `references/when-to-use.md`
