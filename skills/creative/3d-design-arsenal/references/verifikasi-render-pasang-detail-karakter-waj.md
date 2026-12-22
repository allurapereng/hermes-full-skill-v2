# Verifikasi render & pasang detail karakter (WAJIB sebelum melapor)

## Verifikasi render & pasang detail karakter (WAJIB sebelum melapor)

- **Browser CLI `--screenshot` (dan `--headless=new`) menghasilkan kanvas KOSONG untuk halaman WebGL** (~2.000 warna).
  Membuktikan render butuh CDP `Page.captureScreenshot` — skrip siap pakai `/root/hermes3d/cdp_shot.py <url> <out.png>`,
  jalankan dengan interpreter yang punya `websocket-client` (mis. `/root/hermes3d/venv/bin/python`), Chrome `--headless`
  LAMA + `--user-data-dir` baru + `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
  Ambang lulus: **> 8.000 warna unik, gelap < 10 %** pada 1280x577.
- **Server uji statis sering sudah ditempati proyek lain** (sisa sesi lama) sehingga screenshot memperlihatkan halaman
  yang salah. Pilih port acak, cek `ss -ltnp`, lalu verifikasi isi halaman (`curl … | grep '<penanda judul>'`) SEBELUM
  percaya gambar.
- **Perbaikan warna/terang dilaporkan dengan angka**, bukan kata sifat: hitung `len(getcolors())`, persen piksel gelap
  (`r+g+b < 45`) dan luminansi rata-rata dari PNG hasil CDP.
- **Detail karakter di atas animasi rekaman**: temukan tulang lewat `traverse(o => o.isBone)`, tempelkan nomor punggung
  ke tulang `mixamorig:Spine2` (bukan sprite melayang), dan tulis aksi prosedural SETELAH `mixer.update(dt)` dengan
  penjaga `kickCd > 0` supaya animasi Idle/Run tidak tertimpa. Nomor yang menempel tulang ikut bergerak saat pemain lari.
- **Screenshot statis tidak membuktikan gerak** — beberapa frame pada detik berbeda bisa byte-identik; untuk bukti gerak
  pakai `Page.startScreencast` (CDP), atau nyatakan terus terang belum ada.
- Batas berkas screenshot banyak platform: ≤ 262.144 B. Kuantisasi 256 warna (MEDIANCUT + FLOYDSTEINBERG) menurunkan
  frame 290 KB → 107–110 KB.

