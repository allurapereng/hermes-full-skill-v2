---
name: google-health-connect
description: "Use when reading synced Google Health Connect data."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Health Connect

Read the user's synced Google Health Connect data with the `health-cli` binary.
Every command below takes `--provider healthconnect`.

This skill serves Android devices only. If the user's paired device is not an
Android device, it has no data for them — check the `platform` field returned
by `device.list` when you are unsure.

## When to Use

When the user asks about their synced Health Connect data, sync status, or sources:
- All-day metrics/vitals: steps, distance, calories, heart rate, HRV, VO2max.
- Sleep sessions: stages, quality, efficiency, awakenings.
- Workouts: type, duration, calories, distance, HR.
- Sync questions: "data saya sampai tanggal berapa", "kenapa kosong", backfill.
- Bukan untuk: Apple HealthKit/iOS (pakai `apple-healthkit`), data biomarker lab
  (pakai `function-health`), atau menulis/menghapus data pasien. Jangan pakai
  untuk mendiagnosis; skill ini hanya membaca data yang sudah disinkronkan.

## Auth

Device-synced; no login. Data availability depends on the Health Connect
permission being approved on the user's Android device + sync. Use `status` to
see synced ranges and the `backfill_data_source` device action (surfaced in
query `coverage.warning`) to pull a range.

```bash
health-cli auth connect --provider healthconnect
health-cli status --provider healthconnect --start-date 2026-12-01
```

## Perintah nyata

```bash
# status sinkronisasi + rentang tersedia
health-cli status --provider healthconnect --start-date 2026-12-01

# metrik harian (default --interval daily)
health-cli query metrics --provider healthconnect \
  --start-date 2026-12-01 --end-date 2026-12-14 --interval daily

# sesi tidur / workout (tanpa --interval)
health-cli query sessions --provider healthconnect --category sleep \
  --start-date 2026-12-01 --end-date 2026-12-14
health-cli query sessions --provider healthconnect --category workout \
  --start-date 2026-12-01 --fields type,duration,hr_average_bpm

# sampel mentah intraday; tulis CSV agar konteks tidak penuh
health-cli query samples --provider healthconnect --start-date 2026-12-10 \
  --start-time 08:00 --end-time 12:00 --format csv --output /tmp/hr.csv

# cari field yang benar-benar tersinkron
health-cli query metrics --provider healthconnect --list-fields
health-cli query sessions --provider healthconnect --list-categories
```

## Operating Rules

1. Pick the command by data shape: `query metrics` (all-day rollups),
   `query samples` (raw points — only when individual samples matter; prefer
   `metrics` for trends), or `query sessions --category sleep|workout` (discrete
   events).
2. Always pass `--provider healthconnect` and `--start-date`; `--end-date`
   defaults to today. Use current-date context for relative asks ("today",
   "last week"); use sample time bounds for narrow intraday windows.
3. **Coverage:** if a `query metrics`/`sessions` returns `coverage.complete:
   false`, tell the user the data is partial and relay/act on `coverage.warning`
   (run the `backfill_data_source` action, then re-query).
4. `query metrics` defaults to `--interval daily`; sleep spans midnight (include
   both evening start and morning end dates).
5. On empty results, the range likely has no data; widen it, or check `status` /
   coverage and backfill.
6. `daily-metrics` is the only metrics domain, so there is **no `--category`**
   for `query metrics`; `--category` exists only for `query sessions`.
7. `--list-fields` reports `observed: true` only for fields present in this
   user's data; `degraded: true` means the field list could not be read.

## Jebakan

- **Lupa `--provider healthconnect`** = usage error, bukan kegagalan data.
- **Memberi `--category` pada `query metrics`** ditolak; pindahkan ke `sessions`.
- **`multi_node: true`**: jangan menjumlahkan `node_groups`/record lintas device —
  bisa dobel. Filter satu `node_id` atau tampilkan per device.
- **`coverage.complete: false`** tidak boleh dilaporkan sebagai angka final;
  jalankan backfill dulu.
- **Tidur melewati tengah malam** terpotong bila `--end-date` tidak mencakup pagi.
- **GPS `location`** hanya lat/lon; jangan mengarang nama tempat.
- **`delete --all`** menghapus data tersimpan (destruktif); konfirmasi eksplisit.
- **Mengira Android Health Connect punya data iOS** — cek `device.list` `platform`.

## Verifikasi

- `health-cli status --provider healthconnect` mengembalikan kategori dengan
  `earliest_datetime`/`latest_datetime`; rentang yang ditanyakan ada di dalamnya.
- Jumlah record query > 0 dan `coverage.complete` true, atau warning backfill
  dilaporkan ke pengguna.
- Jalankan query yang sama dua kali; angka identik (tidak ada duplikasi device).
- Uji tanggal di luar rentang; harus kosong dengan saran memperlebar rentang.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references

- `references/tooling.md` — Tooling lengkap: semua subcommand, flag, coverage, delete.

## Sumber

- https://developer.android.com/health-and-fitness/health-connect/get-started — izin dan alur baca data.
- https://developer.android.com/health-and-fitness/health-connect/read-data — raw data, foreground/background read.
- https://developer.android.com/health-and-fitness/health-connect/aggregate-data — agregasi dan bucket.
