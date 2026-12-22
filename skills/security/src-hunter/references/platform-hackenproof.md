# HackenProof — akun, token, 2FA, API (ringkas lapangan)

## Bikin akun
- Form: `https://dashboard.hackenproof.com/register` → nickname (32), email, password (64, wajib huruf besar/kecil/angka/min 8), konfirmasi, checkbox terms. Tombol "Create account".
- Cek email masuk → subjek `[HackenProof] Activate your HackenProof account` → tautan `https://dashboard.hackenproof.com/users/<token>/activate`. Buka tautan → mendarat di `/` (pemilih peran "I'm a HACKER" / "I'm a COMPANY").
- Pemilih peran saat belum login mengarah balik ke `/register`; masuk lewat `https://dashboard.hackenproof.com/login` dengan email+sandi.
- Tombol `Login` sering ter-intersep panel kiri (Playwright: "intercepts pointer events"); klik lewat JS:
  `[...document.querySelectorAll('button')].find(x=>/^Login$/i.test(x.innerText.trim())).click()`
  (Enter di kolom sandi tidak selalu men-submit).

## API dashboard (sesi browser)
Rekam dari network log (`page.on("request", ...)`) — prefix nyata `/api/internal/user`, BUKAN `/api/v1/users/me` (tebakan → 404).
- `GET /api/internal/user` → profil: email, nickname, verified, banned, active_ban, otp_required_for_login, kyc
- `GET /api/internal/user/stats/{payout,leaderboard,streak}`
- `GET /api/internal/user/reports?per_page=5&hide_closed=true`
- `GET /api/internal/user/opportunities/{invitations,private,saved}`
- `GET /api/internal/user/navigation`
- `GET /api/v1/hackers/<nickname>` → publik (rank, reputation, links)
- `POST /api/internal/users/sign_in` (email+sandi)

## Token API
- Token dashboard berbentuk JWT (`eyJhbGciOiJIUzI1NiJ9...`, payload: sub=user_id, scp=`user`, exp, jti).
- Bekerja sebagai `Authorization: Bearer <token>` di endpoint `/api/internal/...` (dites: `/api/internal/user` → 200).
- Simpan 0600: `/root/.secrets/hackenproof-main.token` + `/root/.secrets/hackenproof.json` (metadata: nickname, email, poin, aktif).
- Token tidak boleh masuk chat/log.

## 2FA hilang → hanya lewat support
- Tidak ada self-service. Docs: `docs.hackenproof.com/welcome/emergency/reset-2fa` (tambah `.md` untuk versi mentah).
- Caranya: kirim email KE `support@hackenproof.com` DARI alamat email akun yang terdaftar, sebutkan alasan. Proses ≤48 jam.
- Jadi agen tidak bisa membuka 2FA akun orang lain; yang bisa: kirim naskah ke operator untuk dikirim dari Gmail-nya.
- "Matikan yang lama": sesi browser akun lama → `context.clear_cookies()` di profil Playwright-nya, lalu tandai `status: nonaktif` di creds.json.

## Program & gate poin
- API publik tanpa kunci: `https://hackenproof.com/programs-api/programs?by_program_type=bug_bounty&by_status=live` (±100 program; ada di `/root/bugbounty/hackenproof/programs_*.json`, alat `tools/hp_semua.py`, `hp_gate90.py`).
- Field penting: `min_reputation_points` (gate), `submission_cost`, `max_bounty`, `kyc_required`, `poc_required`, `audit_program`.
- Poin akun disimpan di `/root/bugbounty/hackenproof/akun.json` (`{"akun","nickname","poin","aktif","token_file"}`); `hp_gate90.py` membaca `poin` dan memfilter `gate <= poin` (default 90 bila file tak ada). Ganti poin → ubah file itu, bukan kode.
- Akun reputasi 0 belum bisa ambil program bergate; banyak program berbiaya submit → saring `submission_cost == 0`.

## Jebakan
- Register dengan email plus-tag agentmail (`hermes-bb+hp@agentmail.to`) DITERIMA; verifikasi masuk ke inbox yang sama.
- Setelah daftar, jangan menganggap akun langsung aktif — cek inbox untuk tautan activate.
- Login sukses tapi masih di `/login` = tombol tidak terklik, bukan sandi salah.
- `curl` ke dashboard dari VPS kadang `ERR_NETWORK_CHANGED`/000; loop goto 3–5× sebelum menyimpulkan.
