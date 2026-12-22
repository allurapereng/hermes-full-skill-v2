# FOMO: apa yang publik dan apa yang tidak (hasil penyelidikan)

## FOMO: apa yang publik dan apa yang tidak (hasil penyelidikan)
- Halaman `fomo.family/profile/<user>` adalah React Router v7 yang **mengalihkan ke `/`**
  bila belum login. Data profil TIDAK ada di HTML (
  `window.__reactRouterContext` di-stream tapi hanya label UI).
- API ada di `prod-api.fomo.family`. **Publik tanpa auth** hanya:
  `/public/prices`, `/public/market-stats`.
- Semua `/v2/*` (leaderboard, users, trades) menjawab
  `431 {"error":"unauthorized"}`. `/v2/users/current`, `/v2/leaderboard`,
  `/v2/users/{u}` dsb. ditemukan dari bundle JS (`/assets/*.js`), jadi jalur sudah
  diketahui tetapi tetap butuh `Authorization: Bearer <token Privy>`.
- Host lain yang ada: `evm-data.prod-edge.fomo.family` (butuh header auth juga),
  `image-renderer.fomo.cloud` (kartu OG publik: `/og/profile/<u>/card.png`, hanya
  username + jumlah trade + follower, tanpa alamat dompet).
- **Kesimpulan**: untuk memantau profil FOMO, operator harus menempel TOKEN sesi
  sendiri ke panel (disimpan `data/token.txt` mode 600, tidak pernah dikembalikan
  ke browser). Tanpa token, pakai mode DOMPET (isi alamat dompet trader itu).
- Probe agresif ke prod-api memicu Cloudflare `1015` (rate limit) — beri jeda
  ≥1,2 detik antar percobaan dan jangan mengulang beruntun.
- **Akun FOMO TIDAK bisa dibuat otomatis**: email (`/api/v1/passwordless/init`) dan
  dompet (`/api/v1/siwe/init`) dijawab `403 disallowed_login_method`; pintu masuk
  hanya Apple/Google. Jangan menyiapkan inbox/OTP atau mencoba daftar sendiri —
  temboknya di konfigurasi Privy, bukan di skrip. Tanpa token operator: pakai mode
  DOMPET dan jangan mengklaim mode PROFIL hidup.
- Peta otentikasi + tabel endpoint (v1 vs v2, kode 400/401/404) ada di
  `references/privy-auth.md`.

