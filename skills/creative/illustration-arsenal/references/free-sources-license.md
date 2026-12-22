# Sumber ilustrasi/ikon GRATIS — status terverifikasi dari VPS ini (7 Des 2026)

Setiap entri diuji dengan `curl` nyata dari VPS (bukan dikutip dari dokumen).
Kolom **Uji** = hasil permintaan nyata; **Lisensi** = ketentuan pakai.

## Aset jadi (download langsung, tanpa API key)

| Sumber | Perintah uji | Uji (hasil) | Lisensi |
|---|---|---|---|
| **Iconify** (API) `api.iconify.design` | `curl "https://api.iconify.design/search?query=rocket&limit=32"` | 200 · `total=32`, 8 set; `GET /mdi/rocket.svg` → 382 B | MIT untuk API; tiap set punya lisensi sendiri (mdi MIT, material-symbols Apache-2.0) — cek `collections` |
| **Iconify collections** | `curl "https://api.iconify.design/collections"` | 200 · **289 set** ikon | idem |
| **OpenMoji** `cdn.jsdelivr.net/gh/hfg-gmuend/openmoji` | `.../color/svg/1F680.svg` | 200 · 4498 B | **CC BY-SA 4.0** (wajib atribusi) |
| **unDraw** `undraw.co/api/search` + `cdn.undraw.co` | `search?q=team` → `media` → download | 200 · media `team-permissions_1lrk.svg` 15911 B | **bebas, komersial, tanpa atribusi** |
| **SVGRepo** `svgrepo.com/download/<id>/<slug>.svg` | `download/207200/pattern.svg` | 200 · 9055 B | per-ikon (Wikimedia/CC0/MIT/GPL); cek halaman ikon |
| **twemoji / colored set** via Iconify | `GET /twemoji/building-construction.svg` | 200 · 1566 B (SVG warna) | CC-BY 4.0 (twemoji) |

Catatan API Iconify: `/search` **limit minimum 32** (minta `limit=5` tetap balas 32).
Ikon set non-berwarna memakai `fill="currentColor"` → tampil hitam saat dirender ke PNG;
tambahkan `?color=%23RRGGBB` atau ganti `currentColor`.

## API berbayar (pembanding harga, per Des 2026)

| Penyedia | Operasi | Harga |
|---|---|---|
| **Recraft** | vectorize image | **$0.01** (Vectorizer Pro $0.04) |
| **Recraft** | generate raster V4.1 / Flash V2 | $0.035 / **$0.007** |
| **Recraft** | generate **vector** SVG (recraftv4_1_vector) | **$0.08** (Pro $0.30) |
| **Wiro/Seedream 5.5** (kita punya) | teks→gambar / edit | **$0.028** (diukur: task 7599462, 19 s) |
| **Leonardo** (kita punya) | edit/generate | ~$0.046 |

Konklusi biaya: **flat-3D lewat Wiro ($0.028) lalu vektorkan sendiri (gratis, <0.5 s)**
lebih murah daripada Recraft vector ($0.08) atau Vectorizer Pro ($0.04).

## Tidak berhasil / perlu diwaspadai

- unDraw: **jangan** menyusun URL dari slug — sebagian pakai `/illustration/`, sebagian
  `/illustrations/`; pakai `media` dari `api/search` apa adanya.
- SVGRepo: URL `/show/<id>/<slug>` (halaman) ≠ URL unduh; unduh pakai `/download/<id>/<slug>.svg`.
- Blush: lisensinya "worry-free, tanpa atribusi" tetapi **tidak ada endpoint unduh langsung**
  (harus lewat editor web) → tidak masuk pipeline otomatis.
