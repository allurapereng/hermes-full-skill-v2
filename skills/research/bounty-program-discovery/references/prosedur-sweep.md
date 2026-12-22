# Prosedur sweep

## Prosedur sweep

### 1. HackenProof (utama — operator punya akun)

`GET https://hackenproof.com/programs-api/programs?by_program_type=bug_bounty&by_status=live&per_page=100&page=N`;
**selalu pakai `per_page=100`** — tanpa itu endpoint hanya mengembalikan 20 program dan kolam tampak kecil
(`limit`/`per_page=200`/`page=1&limit=200` bukan parameter yang bekerja: `per_page=200` juga berhenti di 100).
Butuh User-Agent browser-like.

**Navigasi halaman yang tahan-500 (wajib, API ini tidak stabil):**
- **`&page=1` selalu dibalas HTTP 500.** Jangan pernah memulai dari `page=1`. Mulai TANPA parameter `page`
  (respons memuat `programs`, `total_items`, `next_page`) lalu lanjutkan memakai **nilai `next_page` dari respons**,
  bukan nomor halaman yang dihitung sendiri.
- 500 di halaman tengah juga terjadi acak. Tangani: **retry 3× dengan jeda 3/6/9 dtk; kalau masih 500, LOMPATI
  halaman itu** dan lanjut ke `next_page+1` — jangan `break`, karena satu halaman gagal membuat kolam tampak hanya
  ~40 padahal `total_items` mis. 157.
- `total_items` adalah sumber kebenaran ukuran kolam; bandingkan jumlah baris yang terkumpul dengannya sebelum
  melaporkan "kolam habis".

- **Filter "belum digarap" tidak datang dari API** — bandingkan sendiri `slug` dengan isi workspace (`ls targets/`):
  slug yang sudah punya direktori = sudah pernah dikerjakan, keluarkan dari daftar meski gate/fee lolos. Tanpa
  langkah ini laporan "program baru" akan menyodorkan target yang sudah kita sapu dan mengulang pekerjaan lama.
- **Respons = dict berkunci `programs`** — bukan list top-level; ambil `d.get('programs')` dulu, jangan iterasi mentah.
- `start_date` format `'%d %b %Y'` (mis. "19 Nov 2026") — parse sebelum hitung usia.
- Field dipakai: `min_reputation_points` (gerbang) · `submission_cost` · `max_bounty` · `paid_rewards` ·
  `total_rewards` · `kyc_required` · `slug`.
- Navigasi gerbang cepat: program gratis dengan gerbang di ATAS poin operator = laporkan sebagai "terkunci, butuh
  +N poin" (1 Low = +10, 1 Medium = +30, 1 High = +50) — itu kerangka opsi naik-poin.
- Detail program `GET /programs-api/programs/<slug>` memuat `hacker_ranks` (leaderboard: rank, nickname,
  reports_amount, reputation) + `hacker_ranks_count`. Proxy "belum ramai" terkuat: **laporan pemain teratas sedikit**
  (mis. <10) walau ratusan peserta terdaftar — peserta bisa mendaftar tanpa mengerjakan; leaderboard yang menentukan.
  Sertakan angka ini di rekomendasi sebagai ukuran peluang tersisa.

### 2. YesWeHack (program Eropa baru tiap minggu; operator BELUM punya akun)

`GET https://api.yeswehack.com/programs?scope=all&page=N` — tanpa auth, 42 program/halaman, UA browser-like.
Urutkan `last_update_at` desc untuk program terbaru/aktif. Field: `report_submission_cost` (EUR) ·
`bounty_reward_min/max` · `vdp` (flag VDP tanpa uang — keluarkan bila operator mau yang berbayar) · `public` ·
`slug` · `title`. Pendaftaran akun YWH = langkah operator bila kena captcha.

### 3. Bugcrowd, Sherlock, Cantina — papan besar yang terbuka tanpa akun

- **Bugcrowd** (JANGAN dilewati — sebelumnya tercatat "tidak terjangkau", sekarang terbukti terbaca):
  `GET https://bugcrowd.com/engagements.json?category=bug_bounty&page=N` (UA browser-like) → 24 engagement/halaman,
  ~120 program publik. Field: `name` · `briefUrl` · `rewardSummary` (objek/JSON-string: `summary`, `minReward`,
  `maxReward`) · `isPrivate` · `accessStatus` · `industryName` · `endsAt`. Buang `isPrivate=true` kalau operator
  tidak diundang.
- **Sherlock** (kontes audit, hadiah USDC, sangat besar): `GET https://audits.sherlock.xyz/api/contests?page=N` →
  `{"items":[…],"has_next":bool,"total":…}` (BUKAN list top-level). `prize_pool` = **micro-USDC** (bagi 1e6);
  `status` `FINISHED`/aktif; `starts_at`/`ends_at` = epoch detik; `private` ada. Ikuti `has_next`.
- **Cantina**: `GET https://cantina.xyz/api/v0/competitions?status=active` → list JSON (nama, url, company,
  prizePool). Halaman biasanya di balik Cloudflare, endpoint JSON-nya tetap terbaca dengan UA browser.

Semua bentuk respons di atas adalah hasil pengambilan langsung — perlakukan sebagai hipotesis yang diuji satu kali
saat sweep mulai, bukan kontrak abadi.

### 3b. Rute terbatas — catat satu baris, jangan buang waktu

- HackerOne: direktori `.json` membalas **406** dan halaman direktori hanya shell SPA (~1,9 KB tanpa JSON tertanam)
  → listing butuh akun, dan pendaftaran terblokir Turnstile dari VPS ini → langkah operator.
- Intigriti: API listing 401 tanpa Bearer — pakai prosedur login ber-autentikasi di §4.
- Vendor tanpa API publik (MSRC, ZDI, huntr, 0din, Immunefi): **jangan buang waktu mencari endpoint** — perlakukan
  halamannya sebagai sumber yang diuji HTTP + grep imbalan (`$…`) atau dikunjungi dengan browser ber-sesi; itu cukup
  untuk memutuskan apakah harganya layak dibuka lebih jauh.

### 4. Intigriti — listing ber-autentikasi (akun operator, KYC ✓)

API publik ditutup (401); jalur terverifikasi end-to-end = Camoufox headless login, lalu tarik listing dari dalam halaman.
JANGAN buang putaran di endpoint token lama (`/core/authentication/token`, grant_type=password + `topt`): hasilnya
tidak konklusif/tidak stabil — langsung ke alur browser di bawah.

Alur login (terbukti, listing ~235 program tersimpan):
1. Parse kredensial dari `creds/intigriti.env` in-process (email, password, secret TOTP) — rahasia tidak pernah dicetak.
2. TOTP dihitung lokal: base32-decode secret → HMAC-SHA1 → 6 digit, window 30 dtk.
3. `Camoufox(headless=True, humanize=True, persistent_context=True, user_data_dir=<profil>, locale="en-US")` —
   TANPA `geoip=True` (menarik dependensi GeoIP dan bikin start gagal).
4. Form login multi-halaman: isi `#Input_Email` → klik `button[name=button]` → **`wait_for_selector('#Input_Password')`**
   → isi → klik `#sign-in-button` → tunggu ±7 dtk. Jangan asumsikan form satu halaman — tanpa wait eksplisit fill
   password menabrak halaman yang belum pindah.
5. Bila URL mengandung `2fa`/`totp`: isi `#Input_TwoFactorAuthentication_VerificationCode` dengan kode TOTP segar
   (fallback locator: `input[name*='Otp']`, `[autocomplete=one-time-code]`).
6. Setelah masuk app.intigriti.com, fetch endpoint listing researcher DARI DALAM konteks halaman (cookie sudah
   terautentikasi) → simpan JSON utuh ke workspace untuk diparse offline.

Semantik field listing — dump Counter + sampel record DULU sebelum memfilter, jangan menebak:
- `launchedAt`/`lastUpdatedAt` = **UNIX EPOCH detik**, bukan string ISO — parser `'%d %b %Y'` ala HackenProof gagal
  diam-diam; `usia hari = (now − epoch)/86400`.
- `confidentialityLevel`: `2` = application-only (DILARANG diuji tanpa Apply + approval), `3`/`4` = level publik.
- `status` numerik; `maxBounty` = objek `{value, currency}` — cek `.value` sebelum menyebut program berbayar.
- Proxy "belum ramai" di Intigriti: `launchedAt` segar (≤1 minggu) + `lastSubmissionAt` kosong/lama — sort
  `launchedAt` desc lalu ambil paling atas; itulah cara program paling fresh ditemukan tanpa akun pendamping.

