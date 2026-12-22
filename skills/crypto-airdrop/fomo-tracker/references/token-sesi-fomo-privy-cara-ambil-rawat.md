# Token sesi FOMO (Privy) — cara ambil & rawat

## Token sesi FOMO (Privy) — cara ambil & rawat
- Login fomo.family → DevTools → Application → Local Storage → `https://fomo.family` →
  key **`privy:token`**. Nilainya JSON: `{"accessToken":"eyJ…","refreshToken":"…","identityToken":"…"}`.
- **Tempel SELURUH JSON-nya**, bukan hanya accessToken: panel menyimpan refresh token
  dan menyegarkan sendiri lewat `POST https://auth.privy.io/api/v1/sessions`
  (header `privy-app-id: cm6h485o300n3zj9yl6vpedq7` + `privy-refresh-token`).
- **Access token hidup ~15 menit** (`exp - iat`). Tanpa refresh, pemantauan mati dan
  API menjawab `401 {"message":"JWT token expired"}` — bukan berarti token salah.
- **Tanda kutip ikut tersalin adalah jebakan nyata**: nilai dari localStorage sering
  ditempel sebagai `"eyJ…"` sehingga header jadi `Bearer "eyJ…` → 401. Panel sekarang
  membersihkan kutip/spasi/`Bearer` otomatis (`_bersih_token`).
- **Jangan tertipu `401` tanpa token.** `/v1/users/<username>` menjawab
  `401 No authorization token provided` saat tanpa token (terlihat seperti "jalur ada"),
  tetapi dengan token yang sah jawabannya **404**. v1 tidak menerima username; jangan
  menyusun `JALUR_KANDIDAT` dengan v1 di depan karena hanya membuang waktu.
- `_umur_access()` membaca klaim `exp` untuk menampilkan sisa detik tanpa membocorkan token;
  `_token_siap()` menyegarkan otomatis bila sisa < 60 s sehingga pemantauan tidak mati
  tiap 15 menit. Kotak **STATUS TOKEN** harus menampilkan VALID / KEDALUWARSA / belum ada
  plus sisa detik dan penanda auto-refresh.
- Kalau token kedaluwarsa saat memantau, tulis pesan `token kedaluwarsa — ambil ulang`
  dan HENTIKAN pemantauan; jangan biarkan panel berputar memutar error 401.

