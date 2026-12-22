# Ikon per bidang + peta dunia (aset yang dipakai halaman ini)

Dua hal yang paling sering harus dibangun ulang dari nol: pemetaan **bidang cerita → ikon** dan **peta dunia
dari koordinat**. Keduanya sudah terbukti dipakai di versi yang disetujui.

## 1. Peta bidang → ikon (OpenMoji, inline SVG)

Kode = codepoint heksadesimal; unduh `https://cdn.jsdelivr.net/gh/hfg-gmuend/openmoji@latest/color/svg/<KODE>.svg`.
Kolom kedua dipakai sebagai variasi agar dua cerita berbidang sama tidak tampil kembar.

| bidang | ikon utama | variasi |
|---|---|---|
| CONFLICT / WAR | `2694` (pedang bersilang) | `1F4A5` · `1F525` |
| SECURITY | `1F6E1` (perisai) | `1F512` |
| ELECTION | `1F5F3` (kotak suara) | `1F3DB` |
| POLITICS | `1F3DB` (gedung parlemen) | `1F4F0` |
| COURTS | `2696` (timbangan) | `1F3DB` |
| ECONOMY | `1F4C9` (grafik turun) | `1F4B5` · `1F4CA` |
| MARKETS / BUSINESS | `1F4CA` | `1F3ED` |
| HEALTH | `1F3E5` (rumah sakit) | `1F9A0` (virus) |
| DISASTER | `1F30A` (gelombang) | `1F6A8` (sirene) |
| CLIMATE | `1F321` (termometer) | `1F30D` |
| SPORT | `1F3C6` (trofi) | `1F3DF` (stadion) · `1F3C5` |
| SPACE | `1F680` (roket) | `1F6F0` (satelit) |
| TECH | `1F4BB` (laptop) | `1F52C` · `1F9EA` |
| MIGRATION | `1F6F6` (kano) | `1F6A2` |
| PROTEST | `1F4E3` (megafon) | `1F4E2` |
| TRANSPORT | `1F6A2` (kapal) | `2708` (pesawat) |
| ENERGY | `1F6E2` (pompa bensin) | `26A0` |
| CULTURE | `1F3AD` (topeng) | `1F3AF` |
| cadangan | `1F4F0` (koran) · `1F3AF` (target) · `1F30D` · `1F4CA` |

Potongan wajib saat inline: buang atribut `width`/`height` bawaan berkas, lalu sisipkan ukuran sendiri.

```python
def sv(cp, size):                      # cp = '1F6A2'
    raw = open(f"iko/{cp}.svg").read()
    raw = re.sub(r'\s(width|height)="[^"]+"', '', raw, count=2)
    return raw.replace('<svg', f'<svg width="{size}" height="{size}"', 1)
```

**Alokator ikon unik** (kartu besar): ambil dari kolam bidangnya dulu, tandai terpakai, jatuh ke kolam global bila habis.

```python
_USED = set()
def unique_icon(field):
    for cp in list(dict.fromkeys(FIELD.get(field.upper(), []) + GLOBAL_FALLBACK)):
        if cp not in _USED:
            _USED.add(cp); return cp
```

Untuk briefs (33+ baris) kolam unik tidak cukup — pilih per CERITA dengan hash tempat (`md5(place)[:6] % len(pool)`),
supaya tidak ada baris tanpa ilustrasi dan tidak semua baris sama.

## 2. Peta dunia dari GeoJSON

- data: `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson`
  (127 massa daratan, ±138 KB — cukup untuk 1024 px, tanpa dependensi)
- proyeksi equirectangular: `x = (lon + 180) / 360 * W`, `y = (90 - lat) / 180 * H`
- render: satu `<path>` per ring pertama tiap poligon (MultiPolygon → ambil `poly[0]`), `fill` abu muda,
  lalu pin `<circle r="8.4" stroke="#fff">` + `<text>` nomor di tengahnya
- pin WAJIB memakai koordinat asli per cerita dan **nomornya sama dengan nomor kartu**, supaya peta bisa dibaca
  bersama grid

Jebakan yang sudah menelan waktu: `lat`/`lon` di data sering `None` atau string → `float()` dalam `try/except`
dan lewati, jangan berasumsi numerik (`pins 0` = peta kosong tanpa galat).
