---
name: maps
description: "Use when geocoding, POIs, routes via OSM."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [maps, osm, nominatim, overpass, osrm, geocoding, routing]
triggers:
  - "cari koordinat atau alamat sebuah tempat"
  - "POI sekitar: restoran, apotek, hotel, ATM"
  - "jarak / waktu tempuh / rute driving-walking-cycling"
  - "location pin Telegram → nearby"
  - "timezone atau bounding box suatu area"
dependencies: [python3 (stdlib saja), jaringan ke nominatim.openstreetmap.org, overpass-api.de, router.project-osrm.org, timeapi.io]
metadata:
  hermes:
    category: productivity
---

# Maps — location intelligence tanpa API key

8 perintah, 44+ kategori POI, hanya Python stdlib. Sumber: OpenStreetMap/Nominatim
(geocode), Overpass API (POI), OSRM (routing), TimeAPI.io (zona waktu). Menggantikan
`find-nearby` lama (flag `--near "<place>"` dan multi-kategori dipertahankan).

Script: `~/.hermes/skills/productivity/maps/scripts/maps_client.py`
(set `MAPS=~/.hermes/skills/productivity/maps/scripts/maps_client.py`).

## When to use

- User kirim location pin (lat/lon) atau bertanya "apa yang dekat sini".
- Perlu koordinat ← nama tempat (`search`) atau alamat ← koordinat (`reverse`).
- Perlu POI berkategori: restoran, kafe, rumah sakit, apotek, hotel, ATM, parkir, museum.
- Perlu jarak/waktu tempuh atau rute antar dua titik, atau zona waktu suatu tempat.
- Perlu daftar POI di dalam area (`area` → `bbox`), bukan radius.

**Bukan untuk:** navigasi turn-by-turn aplikasi peta interaktif; menghitung rute dengan lalu
lintas real-time (OSRM publik tidak punya traffic); pencarian alamat massal/bulk geocoding
(dilarang kebijakan Nominatim — lihat Edge case).

## Perintah

| Tujuan | Perintah |
|---|---|
| Geocode | `python $MAPS search "Eiffel Tower"` |
| Reverse | `python $MAPS reverse 48.8584 2.2945` |
| POI radius | `python $MAPS nearby 48.8584 2.2945 cafe --radius 1500` |
| POI via nama | `python $MAPS nearby --near "Times Square, New York" --category cafe` |
| Jarak | `python $MAPS distance "A" --to "B" --mode driving` |
| Rute | `python $MAPS directions "A" --to "B" --mode walking` |
| Zona waktu | `python $MAPS timezone 48.8584 2.2945` |
| Bounding box | `python $MAPS area "Downtown Seattle"` lalu `bbox S W N E restaurant --limit 30` |

Kategori lengkap + contoh: `references/commands.md`. `--category` boleh berulang.

## Langkah kerja

1. **Tentukan bentuk masukan**: nama tempat → `search`, lat/lon → `nearby`/`reverse`,
   pin Telegram → ekstrak `latitude:` dan `longitude:` dari pesan.
2. **Jalankan perintah**, pipa ke `jq`/`python -m json.tool` bila perlu. Simpan `maps_url`
   untuk tautan tap-to-open.
3. **Saring hasil**: nama, jarak, alamat, `hours`, `phone`/`website` bila ada. Untuk "buka
   sekarang?", jam OSM komunitas tidak selalu mutakhir — verifikasi via `web_search`.
4. **Sajikan** daftar bernomor: nama — jarak — alamat — link peta. Jangan menempel JSON mentah.
5. **Rute**: sebut mode, jarak (km), durasi (menit), dan jalan utama; sebut bila rute
   melewati batas cakupan data (OSRM publik kuat di Eropa/Amerika Utara).

## Contoh

```bash
# pin Telegram di 36.17, -115.14: "cari kafe dalam 1.5 km"
python $MAPS nearby 36.17 -115.14 cafe --radius 1500

# alamat → koordinat → POI, satu jalur
python $MAPS nearby --near "Colosseum Rome" --category restaurant --radius 500

# rute jalan kaki dari hotel ke venue
python $MAPS directions "Hotel Artemide Rome" --to "Palazzo dei Congressi" --mode walking
```

## Edge case

- **Nominatim 429 / lambat** → kebijakan: maksimal **1 request/detik**, wajib `User-Agent`
  pengenal aplikasi (UA default library ditolak), atribusi ODbL ditampilkan, dan bulk
  geocoding tidak diizinkan. Script sudah memberi jeda 1 detik antar request; jangan
  memparallelkan panggilan `search`/`nearby --near`.
- **Overpass timeout** → turunkan radius/`--limit`, atau pakai `area`+`bbox` untuk wilayah
  padat. Script mencoba `overpass-api.de` lalu mirror `overpass.kumi.systems`.
- **Kode pos saja ambigu** (mis. `90210` saja) → tambahkan negara/kota.
- **`nearby` tanpa lat/lon dan tanpa `--near`** → error; salah satu wajib.
- **`distance`/`directions` memakai `--to`** untuk tujuan, bukan argumen posisi kedua.
- **Alamat hasil reverse tidak lengkap** → OSM tidak selalu punya nomor rumah; tampilkan apa
  adanya, jangan karang.
- **OSRM publik** hanya untuk beban ringan/demo; jangan loop ribuan rute.

## Guardrail

- Hormati batas laju dan atribusi OpenStreetMap; jangan menambah scrape bulk.
- Jangan menyajikan jam buka OSM sebagai kepastian tanpa verifikasi.
- Jangan menampilkan koordinat presisi pengguna ke pihak lain di luar konteks permintaan.

## Kriteria selesai

- [ ] Perintah keluar dengan exit 0 dan JSON berisi hasil (atau daftar kosong yang dijelaskan).
- [ ] Setiap baris yang disajikan punya nama + jarak/alamat; link `maps_url` disertakan.
- [ ] Radius/kategori/mode disebut agar user bisa mengoreksi.
- [ ] Untuk "buka sekarang", ada verifikasi kedua atau pernyataan ketidakpastian.

## Verifikasi

- Jalankan `scripts/maps_client.py` pada satu contoh; cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.

## Sumber

- https://operations.osmfoundation.org/policies/nominatim/
- https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL
- https://project-osrm.org/docs/v5.24.0/api/
