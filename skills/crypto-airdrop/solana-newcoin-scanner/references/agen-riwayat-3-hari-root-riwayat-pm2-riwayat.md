# Agen RIWAYAT 3 hari (`/root/riwayat`, PM2 `riwayat`)

## Agen RIWAYAT 3 hari (`/root/riwayat`, PM2 `riwayat`)

Scanner memangkas koin lama (±20 menit), jadi analisa jangka panjang butuh penyimpan sendiri:

- DB terpisah `/root/solscan/data/riwayat.db` (WAL) — **jangan tulis ke solscan.db** saat scanner aktif.
- Tabel `snap(mint,t,mcap,liq,harga)` + `koin(mint, …, pertama, terakhir)`.
- Tiap 5 menit: backfill sekali dari tabel `hidup`, salin snapshot terkini dari `koin`,
  upsert metadata (audit/bonding/holders/domain/xhandle), lalu `DELETE` data > 3 hari.
- Panel `/analisa` membaca riwayat dulu (`sumber_data=riwayat3hari`), fallback ke scanner.
- Panel `/belijual` menggabungkan snapshot riwayat + `hidup`, **lebar candle menyesuaikan rentang**:
  30 dtk (≤1 jam), 5 menit (≤1 hari), 1 jam (>1 hari).
- `pm2 save` setelah menambah proses supaya ikut resurrect setelah reboot.

- **Panel admin tembak memakai URL ABSOLUT** (`fetch('/api/...')`, `href="/"`, `/jos`). Diproksi di
  bawah `/tembak/...` semua panggilan itu menunjuk ke panel anazmedia → 404 → halaman tampak
  **kosong tanpa tulisan**. Solusinya shim yang disuntikkan proksi `solscan/web/panel.py` tepat
  setelah `<head>`: membelokkan `fetch`/`XMLHttpRequest.open`/`a[href^="/"]` ke awalan `/tembak`.
  Tanpa shim ini, login tetap 404 walau halaman HTML-nya terkirim 200 (50 KB).
- Bukti sehat: `POST /tembak/api/masuk_panel` (sandi salah) harus **401**, bukan 404;
  `GET /tembak/api/data` tanpa sesi = **401**.

- **WAJIB cek sintaks JS setelah menyunting HTML panel.** Panel tembak memakai SATU blok
  `<script>` besar; satu salah tulis mematikan seluruh skrip → `masukPanel` jadi `undefined`,
  tombol MASUK tidak bereaksi, dan gejalanya mirip “salah sandi”. Pernah terjadi karena format
  Python `${x:.0f}` tertinggal di template JS. Rutin: ekstrak `<script>` ke /tmp lalu `node --check`.
- Cek cepat di browser: `typeof masukPanel` harus `function`, dan `BASE` harus `/tembakadm`.

