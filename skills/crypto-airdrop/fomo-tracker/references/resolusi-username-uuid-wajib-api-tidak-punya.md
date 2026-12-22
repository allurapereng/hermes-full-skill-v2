# Resolusi username → uuid (wajib, API tidak punya pencarian)

## Resolusi username → uuid (wajib, API tidak punya pencarian)
Urutan yang dipakai `fomo_cari_user`:
1. Kalau target sudah uuid → `GET /v2/users/{uuid}`.
2. Cek simpanan `data/peta_user.json` (handle → uuid). Setiap objek user lengkap yang
   terlihat otomatis dicatat ke sini, jadi pencarian hanya sekali.
3. Bandingkan dengan `GET /v2/users/current` — kalau target = handle pemilik token,
   langsung pakai (ini kasus paling sering: operator memantau akunnya sendiri).
4. Baru pindai `/v2/leaderboard?limit=100&page=N` (maks 10 halaman, jeda 1,2 s).
   **Leaderboard TIDAK bisa dipaginasi**: `page`, `offset`, `cursor`, `skip`, `sort`,
   `sortBy`, `period`, `type` semuanya DIABAIKAN — 10 halaman berturut-turut
   mengembalikan 100 user yang sama (selalu diawali user yang sama). Karena itu
   username di luar 100 teratas MUSTAHIL ditemukan lewat leaderboard; jangan
   menghabiskan kuota rate limit untuk mencoba halaman lebih dalam.

### Cara mendapatkan uuid target (satu-satunya jalan)
- Panel menerima **uuid polos** ATAU **URL utuh** hasil salin dari tab Network
  (`https://prod-api.fomo.family/v2/users/<uuid>/activity?...`); regex di
  `fomo_cari_user` mengambil uuid-nya, jadi operator cukup menempel apa adanya.
- Jalan cepat untuk operator: buka profil target di Chrome → F12 → Console
  (ketik `allow pasting` sekali bila diminta) → tempel saklar ini → buka/refresh
  profil → uuid otomatis tersalin:
  `const of=window.fetch;window.fetch=async(...a)=>{const r=await of(...a);const u=String(a[0]&&a[0].url||a[0]);const m=u.match(/\/v2\/users\/([0-9a-f-]{36})\//);if(m){copy(m[1]);console.log('UUID',m[1])}return r};`
- Alternatif tanpa console: F12 → Network → filter `v2/users` → klik request
  `/v2/users/<uuid>/activity` → Copy → Copy link address.
- **Activity user LAIN terbaca dengan token kita** (diuji: uuid publik → 200, 100
  aktivitas). Jadi begitu uuid ada, memantau orang lain langsung jalan — yang tidak
  mungkin hanyalah mencari uuid dari username.

