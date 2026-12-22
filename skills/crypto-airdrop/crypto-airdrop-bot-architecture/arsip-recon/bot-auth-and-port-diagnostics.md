# Diagnosa Auth Bot & Port — pola lintas-platform

Dua kelas masalah yang berulang di VPS operator: (A) "bot mati" padahal proses hidup, (B) cek port NAT dashboard tanpa nyentuh bot jalan.

---

## A. "Bot mati" = proses HIDUP, tokennya MATI

Kasus nyata: Orbition bot (`/root/orbition-bot/bot.js`, PM2 `orbition` up 46h, tapi log `Token akun1 sudah expired` tiap cycle 4 jam). Operator ngira bot crash — padahal daemon jalan terus, cuma skip kerja karena auth mati.

**Beda "bot mati" vs "token mati" — cek dulu sebelum ngarang diagnosis:**
```
pm2 list                          # status online + uptime? → proses HIDUP
pm2 logs <bot> --nostream --lines 25   # cycle masih jalan tapi skip? → TOKEN mati
```

### CACAT POLA yang berulang (bot JWT + /auth/refresh)
Bot tipe ini biasanya punya `refreshToken()` yang POST ke `/api/auth/refresh` cuma dengan header `Authorization: Bearer <access_jwt>`. Ini GAGAL permanen begitu access token lewat exp, karena:
1. Server (Express/NextAuth-style) baca refresh token dari **cookie httpOnly**, bukan dari Bearer. Bukti: probe langsung balas `401 {"error":"No refresh token"}` bahkan dengan Bearer valid.
2. `withCredentials: true` di axios **tidak ada gunanya di Node** — itu cuma buat browser; Node tidak punya cookie jar. Bot Node harus simpan cookie sendiri dari response login (`set-cookie`) dan kirim balik manual di header `Cookie:`.
3. Logika `ensureValidToken` yang cuma refresh saat `expiringSoon` (threshold sebelum mati) = jebakan: cycle interval > umur sisa token → kelewatan window → mati permanen, cabang refresh gak pernah kesentuh.

**Checklist fix permanen (kalau operator kasih cookie login):**
- Simpan `refresh_token` cookie per-akun di accounts.json (chmod 600)
- Refresh pakai header `Cookie: refresh_token=...` (BUKAN Bearer)
- Coba refresh DULU meskipun access token udah expired — jangan langsung nyerah
- Tangkap `set-cookie` dari response refresh (rotasi!) dan persist lagi — pola THOR: refresh_token one-time, response kasih yang baru + revoke lama
- Decode JWT exp semua token sekaligus buat lihat kapan mati persisnya:
```
node -e "const c=require('./accounts.json');for(const[n,t]of Object.entries(c.tokens)){const p=JSON.parse(Buffer.from(t.split('.')[1]+'==','base64').toString());console.log(n,new Date(p.exp*1000).toLocaleString('id-ID',{timeZone:'Asia/Jakarta'}))}"
```
Catatan: payload cuma punya field `sub` + `exp` (tanpa `iat`) itu normal untuk JWT signed oleh beberapa backend — jangan panik "Invalid Date".

**IMPLEMENTASI SELESAI (Orbition, 14 Sep 2026 — pola reusable):** `bot.js` `/root/orbition-bot` udah dipatch penuh:
- Cookie jar per-akun di `accounts.json -> cookies.<nama>` (map name=value)
- `refreshToken(name, token)` — jalur 1 cookie (header `Cookie:`), jalur 2 fallback Bearer-only; rotasi ditangkap via `parseSetCookies(res)` (pakai `getSetCookie()` biar gak kepotong koma) + `saveCookies()` (value kosong = dicabut server → hapus dari jar)
- `ensureValidToken` TETAP coba refresh meskipun access token UDAH expired (cabang lama `return null` duluan = bug jebakan)
- Response accept `access_token | token | accessToken` (beda backend beda nama field)
- Tool `import-cookie.js <nama> "<paste cookie mentah>"` — parse pemisah `;`/`,`, skip attr Path/Domain/HttpOnly/SameSite, tulis ke accounts.json + chmod 600
Verifikasi live: log berubah dari `Token sudah expired` → `SUDAH expired — coba selamatkan via cookie refresh → ⚠️ belum ada cookie login`. Backup: `backups/bot.js.20260914-*-pre-autorefresh-fix`.

**Cara ambil cookie buat operator (jalur yang dia percaya — F12 → Application → Cookies → origin → kolom Value):**
login dulu di browser sampai sukses masuk dashboard, baru copy. Jangan dikasih instruksi Network tab kalau dia pernah nolak itu (kasus THOR: request refresh gak muncul saat page load → dia marah).

**Dedup endpoint refresh sebelum mikar ulang:** kalau `/api/auth/refresh` balas error khusus, jangan tebak-tebakan endpoint lain — probe body kosong ke beberapa kandidat (`/api/auth/login`, dll) dan baca status: 404 = path gak ada, 401 + pesan spesifik = path bener tapi credential salah. Pesan `No refresh token` = konfirmasi arsitektur cookie-based.

---

## B. Cheat-check port NAT vs PM2 (TANPA nyentuh bot)

Permintaan operator: "cari port kosong, bot yang udah jalan jangan sampe mati, awas aja". Ini tugas READ-ONLY murni.

**SOP (semua perintah pasif, nol restart, nol pm2 delete):**
```
pm2 list --no-color | head -20                     # app apa + status
ss -tlnp | grep -oE ':[0-9]{4,5}' | sort -u        # port yang BENERAN listen
curl -s -o /dev/null -w "%{http_code}" --max-time 5 http://localhost:<port>/   # alive check
```
- **Sumber kebenaran port = `ss -tlnp`, bukan asumsi dari nama bot.** Bot PM2 bisa hidup tapi listen-nya port lain / gak listen sama sekali.
- Slot NAT user (panel Lubu.biz) pola `external:internal`; bandingin daftar internal vs hasil `ss`. Internal yang gak ada di `ss` = slot NAT nganggur.
- **Hairpin limitasi:** dari DALAM VPS, curl ke IP publik sendiri bisa gagal (`HTTP 000`) walau NAT bener — NAT gak bisa loop balik. Jangan simpulkan "rusak". Verdict akhir: suruh operator tes dari browser.
- `iptables -t nat` kosong di dalam VPS itu NORMAL — mapping NAT di-handle hypervisor/panel Lubu, bukan iptables lokal. Jangan panik nyari rule.
- Kalau dashboard udah listen di internal port yang SUDAH ada mapping-nya di daftar NAT operator → tinggal bilang "udah bisa dibuka via external port X", gak perlu nambah apa-apa.
