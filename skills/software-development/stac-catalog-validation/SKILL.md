---
name: stac-catalog-validation
description: 'Use when validating STAC 1.0/1.1 catalogs and items.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [stac, geospatial, json-schema, validation, catalog, offline]
triggers: [validasi STAC, stac-validator, catalog collection item, stac 1.1.0 schema]
dependencies: [python3.10, jsonschema, pytest, stac-valid]
metadata:
  hermes:
    category: software-development
    tags: [stac, geospatial, json-schema, validation, catalog, offline]
    related_skills: [geospatial-python, xarray-coordinate-alignment, radar-satellite-analysis]
---

# Stac catalog validation

## When to use

- Menerbitkan atau mengaudit pohon STAC statis (`Catalog` / `Collection` / `Item`) atau payload item STAC API versi `1.0.0` / `1.1.0`.
- User menyebut `stac-validator`, `stac-valid`, atau minta validasi catalog/collection/item sebelum publish.
- Memvalidasi pohon STAC offline sambil melaporkan aset remote, skema URI tak dikenal, dan skema ekstensi yang tidak dipin sebagai **belum terverifikasi**.
- Membedakan pelanggaran spesifikasi (`spec_violations`) dari temuan konsistensi (`consistency_findings`) dan cek parsial (`partial_checks`).

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: reproyeksi CRS/geometri (`geospatial-python`), membaca header COG/Parquet/Zarr remote, atau analisis radar/satelit (`radar-satellite-analysis`).

## Prasyarat

- Python 3.10+ dengan `jsonschema` (diuji: Python 3.12.10, `jsonschema 4.26.0`, `pytest 9.1.1`).
- `stac-valid` (nama baru `stac-validator`; lihat Jebakan) untuk validasi penuh terhadap skema resmi.
- Untuk mode offline penuh: cache skema yang sudah di-prefetch (`STAC_VALIDATOR_CACHE_DIR`).

```bash
python3 -m pip install "stac-valid>=4.9" jsonschema pytest
stac-validator --help
```

## Aturan versi & ekstensi

Catatan aturan per versi ada di `references/stac-version-and-extensions.md`:

- In STAC `1.1.0`, `bbox` is **prohibited** when `geometry` is `null`; in `1.0.0`, omitting `bbox` when `geometry` is `null` is recommended.
- Common Asset Metadata (`bands`, `data_type`, `nodata`, `statistics`) moved into STAC `1.1.0` core, whereas `1.0.0` relies on `eo` / `raster` extensions (`eo:bands`, `raster:bands`).
- Projection extension `v2.0.0` replaces deprecated `proj:epsg` with `proj:code` (e.g. `"EPSG:32610"`).

## Alur kerja

1. **Pin versi STAC** (`1.0.0` atau `1.1.0`) dan tentukan apakah memakai skema resmi penuh atau subset offline. Jangan mencampur aturan dua versi.
2. **Jalankan cek berlapis**: bentuk dokumen, skema core, invarian (temporal/spatial/links), lalu konsistensi lintas-entitas.
3. **Klasifikasikan temuan** ke `spec_violations`, `consistency_findings`, `partial_checks`, `unverified_remote_resources`.
4. **Verifikasi tanpa melebih-lebihkan cakupan**: laporkan apa yang benar-benar diperiksa dan apa yang tidak.
5. **Uji dengan fixture known-bad** (lihat bawah) sebelum mempercayai hasil "0 temuan".

### Klasifikasi temuan

- **Specification violations** (`spec_violations` — core schema & invariant failures):
  Malformed JSON, non-object roots, invalid field types (`properties: null`, `links: null`, `assets: null`), atau subset schema violations.
- **Additional consistency findings** (`consistency_findings` — structural & cross-entity checks):
  - Item GeoJSON geometry bounds fall outside Item `bbox` beyond tolerance (`1e-6`).
  - Item `collection` property disagrees with parent Collection `id`, or lacks a matching `rel: "collection"` link.
  - Local relative or local `file://` `links` (`child`, `item`, `collection`, `parent`, `root`) or `assets.<key>.href` targets (after `unquote()` URI decoding) do not exist on disk.
- **Partial checks & Unverified remote resources** (`partial_checks`, `unverified_remote_resources`):
  - `partial_checks`: identifies checks verified only via bundled field rules (for example, Projection `v2.0.0` `proj:code` shape) when official extension JSON Schemas are not loaded locally.
  - Remote COG/Parquet/Zarr header readability and GDAL pixel decoding require online authorization or `geospatial-python` / raster tooling.

## Perintah nyata

```bash
# 1. Validasi satu file / URL dengan skema resmi (default: ikuti deklarasi versi di dokumen)
stac-validator ./catalog/collection.json

# 2. Wajibkan ekstensi yang dipakai ikut divalidasi + rekursif ke link anak
stac-validator ./catalog/collection.json --extensions --recursive

# 3. Mode item-collection (feature collection) atau hanya core
stac-validator ./catalog/items.json --item-collection
stac-validator ./catalog/collection.json --core

# 4. Cetak JSON hasil untuk diparse (valid_stac / version / schema)
stac-validator ./catalog/collection.json | python3 -c "
import json,sys
for r in json.load(sys.stdin):
    print(r['path'], r['version'], r['valid_stac'], len(r.get('schema',[])),'schema')
"
```

### Offline penuh: prefetch skema

```bash
# kumpulkan semua skema yang diminta (core, ekstensi, $ref bersarang) ke cache disk
export STAC_VALIDATOR_CACHE_DIR="$PWD/.stac-schema-cache"
stac-validator prefetch ./catalog/collection.json ./catalog/items/*.json

# lalu validasi tanpa jaringan
stac-validator ./catalog/collection.json --extensions --recursive
```

Prefetch gagal keras bila ada unduhan error, ekstensi tak tersedia, atau direktori cache tak bisa ditulis — jadi "berhasil" berarti cache benar-benar mandiri.

### Harness subset offline (pytest)

`references/stac-validation-harness.md` berisi modul `test_stac_validation.py` mandiri:

```bash
cp /root/.hermes/skills/software-development/stac-catalog-validation/references/stac-validation-harness.md /tmp/harness.md
# ekstrak blok kode python dari harness ke test_stac_validation.py, lalu:
python3 -m pytest -W error -v test_stac_validation.py
```

API utamanya `validate_stac_document(doc_path, catalog_root, ...)`; ia menegakkan containment (`is_relative_to`) dan `is_file()` pada dokumen maupun link/asset lokal, dan mengembalikan temuan terstruktur alih-alih exception saat data tertaut rusak.

## Jebakan

- **`pip install stac-validator` sekarang alias** → paketnya diganti nama jadi `stac-valid`; alias tidak berisi kode. Pin ke `stac-valid` dan panggil CLI `stac-validator`.
- **`bbox` dengan `geometry: null` di 1.1.0** → dilarang, bukan sekadar tidak disarankan. Validator 1.1.0 akan menandainya; di 1.0.0 menghilangkannya hanya rekomendasi.
- **`eo:bands` / `raster:bands` di 1.1.0** → Common Asset Metadata sudah pindah ke core (`bands`, `data_type`, `nodata`, `statistics`). Jangan menyalin pola 1.0.0.
- **`proj:epsg` masih dipakai** → Projection v2.0.0 memakai `proj:code: "EPSG:32610"`. Field lama deprecated.
- **Mengklaim "valid" padahal ekstensi tidak divalidasi** → tanpa `--extensions` atau tanpa skema ekstensi lokal, hasil hanya subset. Laporkan di `partial_checks`.
- **`assets.href` remote dianggap sudah dicek** → `https://`, `s3://`, `gs://` hanya masuk `unverified_remote_resources`; header/piksel butuh akses jaringan.
- **Path escape root** → link relatif `../../etc/passwd` atau `file://` di luar `catalog_root` harus ditolak; harness memakai `is_relative_to`. Jangan hanya `Path.exists()`.
- **Persen-encoding di href** → `unquote()` dulu sebelum memeriksa keberadaan file; `%20` pada nama file adalah sumber false positive.
- **Toleransi bbox terlalu ketat** → perbandingan titik geometri vs bbox memakai toleransi `1e-6`; lebih kecil dari itu bisa false positive karena presisi float.
- **Cache tidak di-pin ke container** → validasi "offline" diam-diam mengunduh ulang. Set `STAC_VALIDATOR_CACHE_DIR` dan jalankan tanpa jaringan untuk membuktikan.

## Verifikasi

- Jalankan `stac-validator` pada satu item valid → `valid_stac: true`, `spec_violations` kosong.
- Uji fixture sengaja salah (malformed JSON, `properties: null`, `geometry.type: "Bogus"`, `datetime: null` tanpa `end_datetime`, interval di luar extent Collection, path keluar root) → masing-masing harus memberi temuan, bukan crash.
- `python3 -m pytest -W error -v test_stac_validation.py` lulus; exit 0.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- `references/asli.md`
- `references/stac-validation-harness.md` — harness pytest subset offline
- `references/stac-version-and-extensions.md` — aturan per versi & ekstensi
- Skill terkait: `geospatial-python` (CRS reprojection `set_crs`/`to_crs`, `shapely.make_valid`, sampling raster), `noaa-radar-satellite-fetching`, `radar-satellite-analysis`, `xarray-coordinate-alignment`.

## Sumber

- https://github.com/radiantearth/stac-spec — spesifikasi STAC 1.0.0/1.1.0, field `bbox`, Common Asset Metadata, dan aturan link.
- https://pypi.org/project/stac-valid/ — CLI `stac-validator`, flag `--extensions`/`--recursive`/`--item-collection`, `prefetch` + `STAC_VALIDATOR_CACHE_DIR`.
- https://stac-validator.readthedocs.io/ — dokumentasi validator: skema, cache, dan mode validasi.
- https://stac-extensions.github.io/projection/v2.0.0/schema.json — skema Projection v2.0.0 dengan `proj:code` pengganti `proj:epsg`.
