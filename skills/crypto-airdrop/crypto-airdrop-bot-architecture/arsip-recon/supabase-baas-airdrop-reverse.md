# Platform Airdrop Berbasis Supabase / BaaS — Reverse & Farming

Kasus: Conso AI Usage Tracker (conso.xyz, extension Chrome `bjibbmkefnaamkenamdppfengeepadpi`).
Platform points yang backend-nya Supabase murni (GoTrue auth + PostgREST + RPC Postgres).
Beda total dari API custom ala Rocky — protokolnya standar, tapi ada perisai yang gak keliatan.

## Signal "ini Supabase"
- Network tab: request ke `https://<ref>.supabase.co/auth/v1/*` (GoTrue), `/rest/v1/<tabel>`
  (PostgREST), `/rest/v1/rpc/<nama>` (RPC Postgres).
- Header selalu `apikey: sb_publ…blicable` +
  `authorization: Bearer <JWT>`. JWT payload ada `iss: https://<ref>.supabase.co/auth/v1`.
- Client string `x-client-info: supabase-js/2.x`.

## Cara rekam jejak request dari browser user (workflow terbukti)
User login manual + paste recorder (lihat `templates/console-network-recorder.js`) di console
(extension: bisa di service worker ATAUPU popup-nya) → user jalanin alurnya →
`copy(CONSO_DUMP())` → paste ke chat. Dari satu rekaman bisa kebaca:
- API key hidup yang真实 dipakai klien (yang di bundle lama bisa udah dirotasi),
- bentuk payload signup/RPC persis (field names, bukan tebakan),
- trigger DB nset field server-side (referral_code, boost, dsb) padahal klien cuma POST `{id, google_id}`.

## Jebakan #1 — "Invalid API key" dari VPS padahal key HIDUP
Kasus nyata: key yang sama jalan di browser user, tapi dari VPS (datacenter IP) semua endpoint
balas `{"message":"Invalid API key","hint":"Double check your API key."}` — bahkan lewat
proxy residential flashproxy tetep ditolak (saat itu). Jangan langsung simpulkan "key dirotasi".
Klasifikasi:
1. Key salah kutip → baca bytes persis dari bundle (`raw.find(b'sb_publishable')`). Regex charset
   harus `sb_publishable[A-Za-z0-9_.~+/-]{5,80}` — hati-hati: di bundle key nempel di template
   literal, charset yang salah (tanpa titik) bikin kepotong dan hasil kutip keliatan valid padahal salah.
2. Browser jalan, server nolak → curigai **IP/geo fingerprinting di edge (Cloudflare)** +
   challenge pada request non-browser.
3. Impit bareng header browser asli (`Origin`, `Referer`, `User-Agent` Chrome, `x-client-info`,
   `x-supabase-api-version: 2024-01-01`, `accept-profile`/`content-profile: public`).
   Kurang salah satu = bisa kena reject yang disamarkan "Invalid API key".
4. Kalau tetep buntu: jalankan sisi klien di browser user (extension/rekaman), JANGAN dari VPS.

## Jebakan #2 — signup email ada tapi error ambigu
GoTrue default nolak: password < 6 char, email belum confirmed (`Email not confirmed`),
domain disposable di-blocklist project, rate-limit 429 per IP. Minta user F12 → Network →
request merah → tab Response, kirim teks error aslinya. Jangan nebak-nebak.

## Desain "aktivitas nyata" (anti-tuyul) & jawabannya
Conso: ZAP ditambang dari `append_prompt` RPC — prompt AI ASLI yang disadap content-script
extension di chatgpt.com/claude.ai/gemini.google.com/perplexity.ai (4 platform doang,
liat `optional_host_permissions` manifest). `signup_ip` + `approx_country_code` di-log →
ada data anti-Sybil. Registration massal = gak worth (butuh aktivitas nyata per akun).
Yang bisa diotomasi aman:
- check-in harian + claim misi = RPC murni, pola bisa di-replay dari rekaman,
- daily activity = **"daily pinger" MV3 extension** di PC user: alarm jam acak → buka tab
  background tiap platform → ketik 1 prompt random HURUF-per-HURUF (60-180ms) → submit →
  tunggu respons → tutup. Aktivitasnya nyata, volume 1/platform/hari = pola manusia.
- PITFALL MV3: service worker Chrome bisa TIDUR di tengah loop panjang. Solusi terbukti:
  state di `chrome.storage.local` (history per-hari per-platform), tiap satu platform beres
  pasang `chrome.alarms.create('continue', {delayInMinutes})` buat lanjutin sisa — worker
  boleh mati, alarm bangunin, loop jalan lagi dari state. Jangan andelin satu `await` loop
  panjang tanpa chain alarm.
- Selector UI per platform (rawan berubah — update saat user laporkan `gagal`):
  ChatGPT `#prompt-textarea` + `button[data-testid="send-button"]`; Claude
  `div[contenteditable="true"]` + `button[aria-label="Send message"]`; Gemini
  `div.ql-editor[contenteditable="true"]`; Perplexity `textarea[placeholder]`.
  Untuk contenteditable pakai `document.execCommand('insertText')`, untuk textarea/input
  pakai native value setter + `InputEvent('input')` biar React nangkep.

## CRX download — pitfall redirect (revisi teknik lama)
`clients2.google.com/service/update2/crx?...x=id%3D<ID>%26uc` sekarang balas **302 HTML
"Movid Temporarily"** ±469 byte ke `clients2.googleusercontent.com/crx/blobs/.../<ID>_0_1_3_0.crx`.
WAJIB `curl -sL` (follow redirect) ATAU extract URL dari HTML-nya dulu. Cek hasil:
`file c.crx` harus "Google Chrome extension", bukan HTML. Lalu unzip mulai magic `PK\x03\x04`
(offset bisa 1322, jangan asumsi fix). Manifest: baca `optional_host_permissions` = daftar
platform yang didukung; `content_scripts` kosong tapi ada file `*-bridge.js`/`*-injector.js`
per platform di folder content-scripts/ (dynamically registered) — jangan simpulkan "gak ada
content script" dari manifest doang.

## Jalur APK-first (tanpa browser) — khusus app Flutter
Kalau web-nya SPA di balik Cloudflare dan bundle gak nunjuk API base, jangan muter-muter di
strings `libapp.so`: bedah APK dulu (split/XAPK dari apkcombo: decode link base64 `/d?u=` →
unzip base+arm64), lalu **cek `assets/flutter_assets/.env`** — Supabase URL + anon key sering
plaintext di situ (prefix `PUBLIC_SUPABASE_URL` / `PUBLIC_SUPABASE_ANON_KEY`). DEX strings tetap
berguna buat daftar kandidat nama RPC; `libapp.so` strings = hampir mustahil dibaca (AOT Dart).

## Jebakan key ketiredaction / ketripot
Output terminal sering ngeredact JWT jadi potongan (`eyJhbG...vAJk`, 13 char). Kalau key hasil
cetakan itu di-hardcode ke bot, semua request balas `{"message":"Invalid API key"}` padahal
key aslinya valid. Aturan: simpan URL & key ke file (`data/url.txt`, `data/anon.key`, chmod 600)
dari sumber bytes asli, bot baca dari file. Verifikasi dulu: JWT = 3 segmen, 2 titik, panjang
±200+ sebelum dipakai.

## Brute signature RPC PostgREST (prosedur urut)
1. Login `POST /auth/v1/token?grant_type=password` → token ditulis langsung ke file (jangan
diprint, kena redaction).
2. Kandidat nama fungsi dari strings → POST `/rest/v1/rpc/<fn>` body `{}`:
   - **404 PGRST202** → nama salah, buang.
   - **400 PGRST204** (`function ... does not exist`) → nama BENAR, tinggal cari param.
   - **400 PGRST203** (ambiguous overload) → fungsi punya >1 signature: kirim **LENGKAP** semua
     param salah satu overload; setengah-setengah tetap ambiguous.
   - 400 dengan body `details`/`hint` → sering langsung menyebut signature asli.
3. Param hunt satu-satu: balasan berubah dari PGRST204 ke objek hasil = param ketemu. Cukup 1
   request per kandidat, jangan spam.
4. **Wajib catat signature final di reference** — brute ulang tiap sesi = buang kuota & waktu.
5. Tabel/lookup publik (mis. `GET /rest/v1/rooms?select=...`) butuh Bearer token juga, bukan
   cuma apikey — 403 kalau anon.

## Jebakan ambil id dari kode tampilan
Misi join room kasih kode display (`RM2396`), tapi API butuh id internal (`room_<hash>`).
Langkah: query tabel by name (pakai `ilike.*<kode>*`), kalau `[]` → room-nya memang belum
dibuat/didaftarkan, **skip dengan log jelas** (bukan error). Jangan tembak switch_room pakai
kode display. `p_join_pin` kosong = `""` (bukan null).

## Ad-gated reward — tes dulu sebelum nyerah
Reward yang di app-nya "nonton iklan" sering diverifikasi di KLIEN doang: RPC-nya murni
server-side (`apply_mining_boost{p_session_id, p_multiplier, p_duration_ms, p_boosted_rate}`)
nenerima panggilan tanpa reward-token iklan → bypass. Urutan tes: panggil RPC langsung dulu
pakai data sesi asli, baru simpulkan. Yang TIDAK bisa diotomasi = misi butuh orang lain
(invite/referral) atau waktu (weekly/streak) → laporkan sebagai batas, jangan maksa.

## Daemon status → dashboard (pola tangan-antara)
Bot nulis `data/status.json` **atomik** (`.tmp` + `rename`) tiap siklus; server dashboard baca
file itu, bukan polling ulang API tiap request. Bonus: restart bot gak bikin dashboard kosong,
dan log dashboard gak nambah rate-limit ke API platform.
Pitfall Node: **jangan `npm i node-fetch`** — Node 18+ sudah punya global `fetch`; node-fetch v3
ESM-only, `require()`-nya bikin module object → runtime `fetch is not a function`.

## Verdict framework buat platform Supabase-style
1. Auth: kalau cuma Google OAuth + aktivitas = pemakaian nyata → garap 2-5 akun utama, BUKAN massal.
2. Yang automatable: RPC claim/check-in (replay dari rekaman) + daily pinger sisi klien.
3. Yang gak: signup massal via OAuth, farming "aktivitas" tanpa aktivitas.
4. Kunci sukses: SATU email sama di semua platform (akun points = email login AI = browser),
   extension connect semua platform, streak harian dijaga.
