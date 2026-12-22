---
name: wellally-tech
description: Use when integrating multiple digital health data sources.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [health-data, import, apple-health, fitbit, oura, csv, knowledge-base]
triggers:
  - "import my health data from Apple Health, Fitbit, Oura, or a CSV/JSON export"
  - "query WellAlly.tech knowledge base or recommend articles from health data"
  - "view or normalize imported external health data sources"
dependencies: [python3]
metadata:
  hermes:
    category: software-development
    tags: [health, import, oura, fitbit]
    related_skills: [apple-healthkit, google-health-connect]
---

# Wellally tech

Import data kesehatan dari platform eksternal (Apple Health, Fitbit, Oura, CSV/JSON),
normalisasi ke satu skema lokal, lalu tanya/ rekomendasi artikel dari knowledge base
[WellAlly.tech](https://www.wellally.tech/).

## When to use

- You need to **import or normalize health data** from sources like Apple Health, Fitbit, Oura, or CSV/JSON exports.
- You want to connect personal health data workflows to the **WellAlly.tech knowledge base**.
- The task involves **data import, health-data management, or article recommendations** driven by user health context.
- Contoh pemicu: "Import my health data from Apple Health" · "Connect my Fitbit device" · "Sync my Oura Ring data" · "Import CSV health data file" · "How to import fitness tracker/smartwatch data".
- Contoh pemicu knowledge base: "Articles about hypertension on WellAlly platform" · "Recommend some health management reading materials" · "Recommend articles based on my health data" · "WellAlly knowledge base articles about sleep".
- Contoh pemicu data management: "What health data sources do I have" · "Integrate health data from different platforms" · "View imported external data".

Bukan untuk: sinkronisasi real-time device (pakai connector native seperti `apple-healthkit`); diagnosis/interpretasi klinis; analisis tren kesehatan umum tanpa data eksternal (pakai skill health trend).

## Alur

1. **Identify User Intent** → `identifySource(userInput)`: `apple-health` | `fitbit` | `oura` | `generic-csv` | `generic-json`.
2. **Data Import Workflow**:
   - Apple Health: export ZIP berisi `export.xml` → `readAppleHealthExport(exportPath)` → mapping record (`startDate`, `value`, `sourceName`).
   - Fitbit: `python scripts/import_fitbit.py --csv fitbit_export.csv` atau API (`requests` + token).
   - Oura: buat app di Oura Developer Platform, pakai alur otorisasi yang saat ini didukung (jangan asumsikan personal access token lama masih berlaku) → `python scripts/import_oura.py --date-range 2025-01-01 2025-01-22`.
   - Generic CSV/JSON: `python scripts/import_generic.py health_data.csv --mapping mapping_config.json`.
3. **Normalisasi** ke file lokal standar: `data/profile.json` (weight history), `data/fitness/activities.json` (steps), `data/fitness/heart-rate.json`, `data/sleep/sleep-records.json`, `data/fitness/recovery.json` (Oura readiness).
4. **Knowledge Base Query** → cari artikel WellAlly.tech terkait (keyword kondisi/topik) dan sajikan judul + tautan.
5. **Intelligent Recommendation** → petakan data (mis. sleep < 6 j, steps < 6k) ke artikel + langkah praktis; tandai mana yang panduan umum.
6. **Data Management** → tampilkan sumber, rentang tanggal, jumlah record per file; jangan ubah data asli.

Mapping Apple Health steps:

```javascript
// Example: Apple Health steps mapping
function mapAppleHealthSteps(appleRecord) {
  return {
    date: formatDateTime(appleRecord.startDate),
    steps: parseInt(appleRecord.value),
    source: "Apple Health",
    device: appleRecord.sourceName
  };
}

// Save to local file
saveToLocalFile("data/fitness/activities.json", mappedData);
```

## Perintah kunci

> Catatan: paket skill ini hanya membawa `references/`; skrip impor (`import_fitbit.py`,
> `import_oura.py`, `import_generic.py`) berasal dari repo upstream WellAlly-health.
> Cek `ls scripts/` dulu; kalau belum ada, salin dari upstream sebelum menjalankan.

```bash
python scripts/import_fitbit.py --csv fitbit_export.csv
python scripts/import_oura.py --date-range 2025-01-01 2025-01-22
python scripts/import_generic.py health_data.csv --mapping mapping_config.json
```

```json
{
  "date": "Date",
  "steps": "Step Count",
  "weight": "Weight (kg)",
  "heart_rate": "Resting Heart Rate"
}
```

```javascript
const dataSource = identifySource(userInput);
// Possible returns: "apple-health", "fitbit", "oura", "generic-csv", "generic-json"
```

```javascript
// Apple Health
const appleHealthData = readAppleHealthExport(exportPath);

// Fitbit
const fitbitData = fetchFitbitData(dateRange);

// Oura Ring
const ouraData = fetchOuraData(dateRange);

// Generic CSV/JSON
const genericData = readGenericFile(filePath, mappingConfig);
```

Cek hasil impor:

```bash
python3 -c "import json;d=json.load(open('data/fitness/activities.json'));print(len(d), d[:2])"
```

## Jebakan

- **Apple Health export ZIP puluhan MB**: `export.xml` harus di-stream/parse dengan `ElementTree.iterparse`, bukan `read()` utuh; unit HealthKit bervariasi (`count/min`, `km`, `kcal`).
- **Duplikat antar sumber**: Apple Watch + Fitbit + Oura melaporkan langkah/tidur yang sama; simpan `source`/`device` dan pilih satu sumber per metrik sebelum agregasi.
- **Oura token**: personal access token historis bisa tidak didukung lagi — pakai alur OAuth yang berlaku di dokumentasi Oura saat ini.
- **Mapping CSV salah kolom** → semua nilai jadi `null`/0 diam-diam; validasi beberapa baris pertama sebelum simpan.
- **Timezone & tanggal**: HealthKit `startDate` biasanya UTC/Z; tidur melewati tengah malam harus dipecah per tanggal lokal.
- **Jangan menimpa data lama**: merge by date+source, simpan versi, atau backup dulu.
- **Knowledge base bisa tidak terjangkau** → beri tahu user dan jangan karang judul/URL artikel.
- Skrip impor mungkin belum ada di repo (skill ini berisi dokumentasi + panduan); cek `ls scripts/` sebelum menjalankan.

## Rujukan

- references/asli.md — fitur, trigger, langkah 1-4 (10 KB)
- references/detailed-guide.md — mapping, skrip impor, tool limitations (11 KB)

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menaruh token API di repo atau log; ambil dari env.
- Output bukan nasihat medis; rekomendasi artikel = bahan bacaan, bukan resep.
- Jangan mengarang artikel, DOI, atau angka; sumber tidak tersedia → sebut tidak tersedia.

## Kriteria selesai

- [ ] Sumber terdeteksi (`apple-health`/`fitbit`/`oura`/`generic-*`) dan dipilih workflow-nya.
- [ ] File impor ada di `data/...` dengan jumlah record dilaporkan.
- [ ] Mapping kolom diverifikasi pada ≥3 baris pertama.
- [ ] Setiap record membawa `source` (dan `device` bila ada) untuk dedupe.
- [ ] Rekomendasi artikel berisi judul + URL, atau pernyataan "tidak tersedia".

## Verifikasi

- Jalankan impor 2× dengan file sama → jumlah record stabil (tidak dobel).
- Uji mapping salah (kolom tidak ada) → harus gagal/peringatan, bukan nol diam-diam.

## Sumber

- https://github.com/huifer/wellally-health/blob/main/skills/wellally-tech/SKILL.md
- https://mcp.directory/skills/wellally-tech
- https://skills.cat/skills/huifer/wellally-health/wellally-tech
- https://www.wellally.tech/
