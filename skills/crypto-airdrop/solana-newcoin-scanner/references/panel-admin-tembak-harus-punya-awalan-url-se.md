# Panel admin tembak: harus punya awalan URL sendiri

## Panel admin tembak: harus punya awalan URL sendiri

Panel menghitung `const BASE = location.pathname.replace(/\/+$/,'')` lalu memanggil
`fetch(BASE + '/api/...')`. Jadi kalau dibuka di `/tembak/setingan`, semua panggilan jadi
`/tembak/setingan/api/...` → **404** → halaman tampak kosong dan login SELALU gagal
(walau `/tembak/api/masuk_panel` sendiri sehat 401/200).

- Solusi: sajikan panel di awalan tersendiri **`/tembakadm/`** (BASE = `/tembakadm`), proxy
  meneruskan GET+POST `/tembakadm/*` → 8099 `/*`. `/tembak/setingan` = **302** ke `/tembakadm/`.
- Shim `fetch`/`XHR`/`a[href]` hanya dipakai kalau panel terlanjur dibuka di `/tembak/...`;
  untuk `/tembakadm/` shim TIDAK diperlukan (malahan bisa merusak karena dobel awalan).
- Cek cepat: `curl -X POST /tembakadm/api/masuk_panel` harus 401 (bukan 404),
  dan `grep "const BASE"` di HTML memberi `/tembakadm`.

- **“Wajib naik” harus berarti SEDANG hijau, bukan hijau sejak rilis.** `naik_awal`
  (`mcap/(1+h24)`) tetap positif lama setelah pump selesai — koin yang sedang dibuang (−12%)
  masih lolos. Sebelum menembak, pindai memanggil `/api/cek?ca=` dan memakai **momentum pendek**:
  `naik_pendek` (selisih mcap snapshot ~1 menit) → `m5` → `h1`; kalau < `pil_naik_min`, lewati.
  Bukti: BONERO dibeli saat +24,3% segar; SkyAI dilewati karena −18,59%.
- `/api/cek` mengembalikan `harga` (priceUsd) juga — pindai memakainya sebagai harga masuk,
  supaya tidak perlu memanggil Dexscreener sendiri.
- **Kuota Dexscreener harus dibagi**: jalur kilat 14 permintaan/putaran. Pada 3 detik (280/menit)
  tidak tersisa kuota untuk `/api/cek`/analisa → “harga tak terbaca”. Pakai jeda **6 detik**,
  satu gerbang `_dex_json` (jarak min 0,28 s + retry), dan cache `/api/cek` 15 detik.

