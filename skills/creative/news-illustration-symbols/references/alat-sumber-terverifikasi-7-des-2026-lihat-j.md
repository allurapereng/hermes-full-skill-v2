## Alat & sumber terverifikasi (7 Des 2026 — lihat juga `illustration-arsenal`)

- **Set ikon siap pakai** (bila tidak ingin menggambar sendiri): Iconify API — **289 set** terverifikasi.
  `python3 /root/.hermes/skills/creative/illustration-arsenal/scripts/sources.py iconify search "container"`.
  Pakai SATU set per halaman (jangan campur set: viewBox & ketebalan garis berbeda).
- **Raster → SVG** bila butuh simbol vektor dari gambar: `illustration-arsenal/scripts/vectorize.py
  in.png out.svg --colors 8` (uji: **9%** ukuran PNG, 698 path, 0,5 s).
- Simbol sendiri (`scripts/simbol.py`) tetap sumber utama bila butuh **ciri khas cerita** yang tidak
  ada di set generik (lihat §"Cara menggambar simbol baru").

Pelajaran baru dari uji 7 Des:

- Ikon Iconify monokrome memakai `fill="currentColor"` → **hitam total** saat diraster ke PNG;
  ganti `fill` dulu (atau `?color=%23RRGGBB`), baru tempel ke blok ilustrasi.
- API Iconify `/search` limit minimum **32** (minta 5 tetap 32) — filter sendiri di klien.
- Simbol ber-gradien tidak bisa divektorkan murah; pertahankan aturan "flat 2–3 warna per simbol".

