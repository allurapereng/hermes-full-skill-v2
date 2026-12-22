# Riset Platform Airdrop Berbentuk Chrome Extension (studi kasus: Conso AI Usage Tracker, Sep 2026)

Extension ID: `bjibbmkefnaamkenamdppfengeepadpi` (CONSO · AI Usage Tracker, conso.xyz, v0.1.3).
Semua teknik di file ini terverifikasi live di sesi itu. Yang BELUM terverifikasi diberi label jelas.

## 1. Unduh + unpack CRX tanpa browser

```bash
curl -s -o ext.crx "https://clients2.google.com/service/update2/crx?response=redirect&prodversion=129.0.0.0&acceptformat=crx3&x=id%3D<ID-EXTENSION>%26uc"
```

- Header CRX3 panjangnya VARIABEL — jangan parse header. Cari magic ZIP `PK\x03\x04` dan potong dari offset itu:
  ```python
  raw = open('ext.crx','rb').read()
  open('ext.zip','wb').write(raw[raw.find(b'PK\x03\x04'):])
  ```
- `unzip ext.zip` → `manifest.json`, `background.js` (service worker), `chunks/*.js`, `content-scripts/`.

## 2. Apa yang di-grep dari bundle

| Cari | Pola | Dapat |
|---|---|---|
| Backend | `https://[a-z]{15,25}\.supabase\.co` | project ref |
| Key | `sb_publishable[A-Za-z0-9_.~-]{20,}` | publishable key |
| RPC bisnis | rpc\(`[a-z_]+`\) | daftar fungsi reward |
| Flow auth | signUp, signInWithOAuth, pkce | mekanisme signup |
| Endpoint custom | /api/extension/, x/ | jembatan X/Twitter dll |

PITFALL KEY (terjadi beneran): regex pendek motong karakter `.` di dalam key → gue salah simpulkan "key dirotasi/mati". Key berekstraksi utuh justru ditolak server dari VPS — penyebabnya BUKAN key (lihat §4). Kalau ragu, extract ulang pakai `bytes.find` + print `repr()`, bukan grep regex doang.

## 3. Recorder jaringan untuk operator (alur debug "lu rekam, gue baca")

Traffic extension Supabase lewat **service worker**, bukan halaman web. Tempel `templates/console-network-recorder.js` di DUA tempat:
1. `chrome://extensions` → link **"service worker"** pada kartu extension → DevTools → Console
2. Popup extension → klik kanan → **Inspect** → Console

Chrome minta ketik `allow pasting` sekali. Operator jalankan alurnya pelan (signup → OTP → redeem → check-in → connect X), lalu `copy(NET_DUMP())` → paste ke chat. `copy()` mengembalikan `undefined` = NORMAL (sudah masuk clipboard). Kalau clipboard diblok: blob-download (`a.download` trick, ada di template). Kirim hasil tersaring aja kalau kepanjangan: `copy(JSON.stringify(window.__NET_REC.filter(e=>e.flag)))`.

Yang kebongkar dari rekaman yang nggak bisa dari bundle: header persis (apikey + Bearer JWT), payload RPC asli, urutan panggilan, dan respons error yang membocorkan nama argumen (mis. `invalid access code` dari `redeem_access_code {p_code}`).

## 4. JEBAKAN: "Invalid API key" dari server != key mati

Kondisi terverifikasi: key yang SAMA menghasilkan HTTP 200 dari browser operator (ada di trace), tapi 100% `"Invalid API key"` dari VPS — bahkan lewat proxy residential (flashproxy http). Kesimpulan yang BENAR: **penyaringan IP/ASN di edge (Cloudflare/WAF), bukan rotasi key**.

Aturan main:
- JANGAN pernah klaim "key expired/dirotasi" kalau ada bukti key yang sama masih jalan di device operator — minta rekaman dulu (pola §3), baru bandingkan.
- Test berjenjang sebelum vonis: VPS langsung → proxy residential → browser operator. Beda hasil antar jalur = IP filtering.
- Konsekuensi operasional: bot replay RPC dari VPS bisa buntu total tanpa jalur IP-out yang sama dengan user. Jangan buang waktu bikin bot sebelum jalur egress terbukti kebuka (status Conso: BELUM terpecahkan).

## 5. Framework verdict kelayakan (jawab pertanyaan "ini sama kayak Rocky gak?")

Nilai DUA sumbu terpisah sebelum tulis kode:

**Sumbu A — mekanisme signup:**
- email+password (+OTP temp-mail) → massal BISA (Rocky, Interstice)
- Google OAuth → massal MATI (Conso — butuh akun Google asli, anti-bot brutal)
- Passkey/WebAuthn → sulit (Edel/Lattice — perlu authenticator virtual)

**Sumbu B — sumber reward:**
- RPC claim/check-in → bisa replay = farmable massal
- aktivitas asli terekam klien (`append_prompt`, bridge content-chatgpt/claude/gemini/perplexity) → tuyul mati, akun asli hidup
- verifikasi sosial (`tweet_not_found`, cek post X) → butuh akun X asli (MemeBitcoin, Conso tweet mission)

Keputusan: multi-akun masif HANYA kalau A=email+OTP **dan** B=RPC-replayable. Kasus Conso: A=Google OAuth, B=keduanya (check-in 2 ZAP replayable + ZAP mining butuh AI usage asli) → verdict: **2-5 akun serius + bot check-in harian, BUKAN mesin tuyul**.

## 6. Peta schema Conso (referensi, hasil trace tervalidasi)

- Tabel `consousers`: `id`(=auth uid), `google_id`, `consoname`, `total_zaps`, `referral_code`(CONSO-XXXXX), `referred_by`, `current_streak`, `longest_streak`, `boost_factor` (referral → 1.05), `daily_zaps_earned`, `x_user_id/x_username`, `is_banned`, `signup_ip`.
- Row user DIBUAT DARI KLIEN: `POST rest/v1/consousers {id, google_id}` → field lain diisi RLS/trigger server.
- RPC: `redeem_access_code(p_code)` | `redeem_referral_code(p_code)`→204 | `is_consoname_available(p_consoname)` | `claim_daily_mission(p_mission_id,p_claim_ref)`→jumlah zaps | `get_todays_mission_claims` | `get_daily_activity(p_start,p_end,p_platform)` | `get_hourly_activity(p_platform)` | `get_lifetime_platform_stats` | `get_avg_session_minutes(p_platform,p_days)` | `get_my_leaderboard_rank` | `append_prompt` | `claim_bonus_mission` | `get_prompts`.
- Tabel `bonus_missions` kebaca klien (`?active=eq.true`): checkin=2 ZAP/hari, tweet=3/hari (min 40 char, mention @conso_xyz, 1 lampiran), article=15 sekali (250 kata, 2 lampiran).
- JWT Supabase GoTrue exp ±1 jam — refresh otomatis oleh extension; bot server-side butuh jalur refresh (email+password GAK ADA, OAuth-only).
- Header klien wajib: `apikey`, `authorization: Bearer <jwt>`, `content-profile/accept-profile: public` untuk RPC/tabel.

## 7. Temuan lintas-platform yang membantah asumsi awal

- "Supabase punya captcha bawaan di signup" — field `gotrue_meta_security.captcha_token` ADA di klien tapi trace live menunjukkan signup Google OAuth jalan TANPA captcha apa pun. Field ada != aktif. Jangan bangun strategi di atas field yang belum diuji.
- Bedakan "sama" secara PROTOKOL (email→OTP→JWT, pola Rocky) vs "sama" secara MESIN (custom API vs Supabase jadi). Yang nentuin kelayakan bot itu sumbu A+B di §5, bukan kemiripan alur UI.
