## Jalur CEPAT (harga/mcap live) di /belijual

- `_jalur_kilat()` = thread latar: Dexscreener batch 30 mint tiap **3 detik** → `GET /api/kilat`
  ({mcap, harga, liq, m5/h1/h6, beli/jual}). UI memanggilnya tiap **1 detik** dan hanya menambal
  kartu (`data-mint` + `data-awal`) — tidak menggambar ulang.
- **30 ms tidak mungkin**: batas Dexscreener ±300 permintaan/menit; 420 koin = 14 permintaan.
  30 ms → ±1.400/menit (diblokir). Terukur: batch30 = 50–150 ms, jadi 3 detik/putaran ≈ 280/menit.
  Untuk tiap-30 ms perlu feed berbayar (Helius/Geyser/Birdeye).
- **Holder dari rantai** `getProgramAccounts` (SPL Token + Token-2022, `dataSlice` 0 byte, filter
  memcmp mint) → hitung akun token. Cepat (0,04–0,3 dtk) tapi mahal kalau semua koin: pakai
  12 thread, hanya koin yang belum ada angkanya, retry 3× (RPC menolak saat paralel), cache 30 menit.
  Hasil di VPS: 413 dari 419 koin terukur (±0,5% sisanya baru rilis).
- Angka holder = **jumlah akun token** (bisa sedikit lebih tinggi dari jumlah dompet unik) — tulis
  sumbernya di kartu (`rantai (akun token)` / `scanner`).
- Jangan paksa semua koin ke rantai tiap refresh: pernah 2,5 menit/refresh dan RPC mulai menolak.

