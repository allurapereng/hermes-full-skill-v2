---
name: apple-healthkit
description: "Use when reading synced Apple HealthKit data."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Apple Health

Read the user's synced Apple HealthKit data with the `health-cli` binary. Every
command below takes `--provider healthkit`.

This skill serves iOS devices only. If the user's paired device is not an
iPhone, it has no data for them — check the `platform` field returned by
`device.list` when you are unsure.

# Data Source

Despite synced from Apple HealthKit, do not assume the data originated from iOS
devices only. It could come from other sources/devices which share data with
Apple HealthKit (watch, third-party apps, scales).

## When to Use

When the user asks about their synced HealthKit data, sync status, or sources:
- All-day metrics/vitals: steps, distance, calories, heart rate, HRV, VO2max.
- Sleep sessions: stages, quality, efficiency, awakenings.
- Workouts: type, duration, calories, distance, HR.
- Sync questions: rentang data, data hilang, backfill, atau "dari mana data ini".
- Bukan untuk: Google Health Connect/Android (pakai `google-health-connect`),
  biomarker lab (pakai `function-health`), atau diagnosis medis. Jangan menulis
  data health ke store tanpa izin eksplisit.

## Auth

Device-synced; no login. Data availability depends on the on-device Health
permission + sync. Use `status` to see synced ranges and the
`backfill_data_source` device action (surfaced in query `coverage.warning`) to
pull a range.

```bash
health-cli auth connect --provider healthkit
health-cli status --provider healthkit --start-date 2026-12-01
```

## Perintah nyata

```bash
# rentang tersinkron
health-cli status --provider healthkit --start-date 2026-12-01

# metrik harian (default --interval daily)
health-cli query metrics --provider healthkit \
  --start-date 2026-12-01 --end-date 2026-12-14 --interval weekly

# sesi tidur / workout (tanpa --interval)
health-cli query sessions --provider healthkit --category sleep \
  --start-date 2026-12-01 --end-date 2026-12-14
health-cli query sessions --provider healthkit --category workout \
  --start-date 2026-12-01 --fields type,duration,hr_average_bpm

# sampel mentah intraday; tulis CSV agar konteks tidak penuh
health-cli query samples --provider healthkit --start-date 2026-12-10 \
  --start-time 08:00 --end-time 12:00 --format csv --output /tmp/hr.csv

# discovery field
health-cli query metrics --provider healthkit --list-fields
health-cli query sessions --provider healthkit --list-categories
```

## Operating Rules

1. Pick the command by data shape: `query metrics` (all-day rollups),
   `query samples` (raw points — only when individual samples matter; prefer
   `metrics` for trends), or `query sessions --category sleep|workout` (discrete
   events).
2. Always pass `--provider healthkit` and `--start-date`; `--end-date` defaults
   to today. Use current-date context for relative asks ("today", "last week");
   use sample time bounds for narrow intraday windows.
3. **Coverage:** if a `query metrics`/`sessions` returns `coverage.complete:
   false`, tell the user the data is partial and relay/act on `coverage.warning`
   (run the `backfill_data_source` action, then re-query).
4. `query metrics` defaults to `--interval daily`; sleep spans midnight (include
   both evening start and morning end dates).
5. On empty results, the range likely has no data; widen it, or check `status` /
   coverage and backfill.
6. `daily-metrics` is the only metrics domain, so there is **no `--category`**
   for `query metrics`; `--category` exists only for `query sessions`.
7. Workout field contoh: `average_speed_mps`, `elevation_gain_meters`,
   `hr_average_bpm`, `is_indoor`. Nama field sama antar provider.

## Jebakan

- **Lupa `--provider healthkit`** = usage error, bukan data kosong.
- **Data berasal dari perangkat lain** yang menulis ke Apple Health (watch,
  aplikasi pihak ketiga); jangan sebut "dari iPhone" tanpa cek sumber.
- **`multi_node: true`**: jangan menjumlahkan lintas device; bisa dobel.
- **`coverage.complete: false`** harus di-backfill sebelum melaporkan angka final.
- **Tidur melewati tengah malam** terpotong bila `--end-date` tidak mencakup pagi.
- **Sampel padat** membanjiri konteks; pakai `--output` dan baca CSV dengan skrip.
- **`delete --all`** menghapus record tersimpan; jangan jalankan tanpa konfirmasi.
- **Disconnect** tidak bisa lewat CLI: arahkan Settings → Connectors → Apple Health.

## Verifikasi

- `health-cli status --provider healthkit` mengembalikan kategori + rentang;
  tanggal yang ditanyakan berada dalam rentang.
- Query mengembalikan record > 0 dan `coverage.complete` true, atau warning
  backfill diteruskan ke pengguna.
- Jalankan query sama dua kali; angka identik dan tidak dobel antar node.
- Uji tanggal di luar rentang; hasil kosong dengan saran memperlebar rentang.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references

- `references/tooling.md` — Tooling lengkap: subcommand, flag, coverage, multi-device, delete.

## Sumber

- https://developer.apple.com/documentation/healthkit/reading-data-from-healthkit — tiga cara membaca HealthKit store.
- https://developer.apple.com/documentation/healthkit/hkhealthstore/requestauthorization(toshare:read:) — izin baca/tulis per tipe data.
- https://developer.apple.com/documentation/healthkit/hkhealthstore — API HKHealthStore.
