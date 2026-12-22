---
name: astropy
description: "Use when astropy handles units, coords, FITS, cosmology."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [astronomy, units, coordinates, fits, cosmology, wcs]
metadata:
  hermes:
    category: software-development
---

# Astropy

## When to use

- Kode astronomi butuh kuantitas ber-unit (Jy→mJy, pc→km), konversi koordinat (ICRS, Galactic, FK5, AltAz),
  atau transformasi WCS piksel↔dunia.
- Membaca/menulis/memanipulasi FITS (gambar atau tabel), katalog tabel, cross-match, filter, join.
- Perhitungan kosmologi (luminosity distance, lookback time, Hubble parameter) atau penanganan waktu presisi
  (UTC, TAI, TT, TDB; JD, MJD, ISO).
- **Bukan untuk:** astrologi; scraping/ephemeris planet (pakai `astropy.coordinates` solar-system bodies atau
  library khusus); analisis gambar astronomi tingkat pipeline (pakai `photutils`/`reproject`); mengolah CSV
  biasa tanpa unit (pakai `pandas`).

## Alur kerja

1. **Pasang & cek versi** — `python3 -c "import astropy; print(astropy.__version__)"`; pasang dengan uv/pip bila
   belum ada. Jangan mengklaim tersedia sebelum impor berhasil.
2. **Tentukan besaran** — selalu tempelkan unit (`100 * u.pc`), konversi dengan `.to()`; pakai equivalencies untuk
   spectral/doppler/parallax, dan log units untuk magnitude.
3. **Koordinat** — buat `SkyCoord` dengan frame eksplisit; cek frame sebelum `transform_to`; hitung separasi
   (`separation`) dan position angle.
4. **Waktu** — set `scale=` (utc/tt/tdb) dan format (jd/mjd/iso); untuk AltAz sediakan `obstime` + `location`.
5. **FITS** — buka dengan context manager (`with fits.open(...) as hdul:`), pakai `memmap=True` untuk file besar;
   jangan pernah `hdul.close()` tanpa `try/finally`.
6. **Tabel & cosmology** — `QTable` untuk kolom ber-unit, masked column untuk data hilang; pilih model kosmologi
   eksplisit (`Planck18`, `FlatLambdaCDM`) dan sebut asumsinya.
7. **Verifikasi angka** — cetak nilai + unit, bandingkan dengan nilai acuan, dan uji satu input salah.

## Perintah nyata

```bash
# instalasi
uv pip install astropy
uv pip install 'astropy[all]'        # dependensi opsional lengkap
python3 -c "import astropy; print(astropy.__version__)"
```

```python
import astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astropy.io import fits
from astropy.table import Table
from astropy.cosmology import Planck18

# Units and quantities
distance = 100 * u.pc
distance_km = distance.to(u.km)

# Coordinates
coord = SkyCoord(ra=10.5*u.degree, dec=41.2*u.degree, frame='icrs')
coord_galactic = coord.galactic

# Time
t = Time('2023-01-15 12:30:00', scale='utc')
jd = t.jd  # Julian Date

# FITS files
with fits.open('image.fits', memmap=True) as hdul:
    data = hdul[0].data
    header = hdul[0].header

# Tables
table = Table.read('catalog.fits')

# Cosmology
d_L = Planck18.luminosity_distance(z=1.0)

# Posisi di langit
print(coord.separation(coord_galactic).deg)
```

```python
from astropy.coordinates import SkyCoord, EarthLocation, AltAz
import astropy.units as u
from astropy.time import Time

c = SkyCoord(ra='05h23m34.5s', dec='-69d45m22s', frame='icrs')
c_gal = c.galactic
print(f"l={c_gal.l.deg}, b={c_gal.b.deg}")

observing_time = Time('2023-06-15 23:00:00', scale='utc')
observing_location = EarthLocation(lat=40*u.deg, lon=-120*u.deg)
aa_frame = AltAz(obstime=observing_time, location=observing_location)
c_altaz = c.transform_to(aa_frame)
print(f"Alt={c_altaz.alt.deg}, Az={c_altaz.az.deg}")
```

## Jebakan

- **Tanpa unit = bug**: menambah `Quantity` dengan float biasa melempar `UnitConversionError`; jangan
  menghilangkan unit hanya agar kode jalan.
- `SkyCoord` tanpa `frame` bisa ambigu; selalu sebut frame. Transformasi AltAz membutuhkan `obstime` + `location`
  atau error; IERS data mungkin diunduh (butuh jaringan).
- `Time` dengan skala salah (UTC vs TT) menggeser detik presisi; sebut skala untuk timing.
- `fits.getdata` menutup file; untuk header + data plus memmap gunakan `with fits.open(...)`.
- Kolom tabel dengan missing value harus masked (`MaskedColumn`), bukan diisi 0.
- `Planck18` mengasumsikan parameter tertentu; jangan campur model kosmologi dalam satu perhitungan tanpa menyebut.
- `astropy` tidak terpasang default di runtime ini; cek impor dulu sebelum menjalankan contoh.
- WCS yang tidak valid membuat `all_pix2world` memberi hasil sampah; cek `WCS` validity dulu.

## Verifikasi

- `python3 -c "import astropy; print(astropy.__version__)"` keluar 0 dan versi tercetak.
- `(100*u.pc).to(u.km)` menghasilkan angka ber-unit; uji `.to(u.kg)` harus melempar `UnitConversionError`.
- `Planck18.luminosity_distance(z=1.0)` keluar `Quantity` ber-unit Mpc; bandingkan dengan nilai acuan.
- FITS dibaca ulang dua kali dengan nilai identik; file tertutup setelah context manager.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://docs.astropy.org/en/stable/units/
- https://docs.astropy.org/en/stable/coordinates/
- https://docs.astropy.org/en/stable/io/fits/
- https://docs.astropy.org/en/stable/cosmology/

## Rujukan

- references/asli.md
- references/coordinates.md
- references/cosmology.md
- references/fits.md
- references/tables.md
- references/time.md
- references/units.md
- references/wcs_and_other_modules.md
