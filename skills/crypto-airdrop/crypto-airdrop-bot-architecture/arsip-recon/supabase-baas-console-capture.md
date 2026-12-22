# Supabase/BaaS reverse via operator network capture

Kapan: target airdrop backend-nya Supabase (GoTrue+PostgREST+RPC) ATAU Chrome-extension
airdrop yang auth-nya OAuth (agent gak bisa login sendiri).

## CRX offline (gak perlu browser agent)
- Unduh: `curl "https://clients2.google.com/service/update2/crx?response=redirect&prodversion=129.0&acceptformat=crx3&x=id%3D<ID>%26uc"`
- CRX3 = header protobuf + ZIP. JANGAN baca header — cari magic `PK\x03\x04` (bytes),
  slice dari situ → zip lain → unzip. Asumsi panjang header fix = jebakan.
- `manifest.json` = versi. `background.js` = service worker, rumah API key & supabase client.
  `chunks/*.js` = UI popup; cek fitur tersembunyi (mis. "Continue with Email").
- Grep: `sb_publishable_`, `\.supabase\.co`, `rpc/`, `/auth/v1/`, `api/extension`.

## Console recorder "lu rekam gue baca"
Snippet monkey-patch `window.fetch` + `XMLHttpRequest.open/send`, simpan array of
`{via,t,url,method,reqH,reqB,status,resB,resH,flag}` ke `window.__REC`:
- `res.clone()` sebelum `.text()` — kalau tidak body ke-consume, app rusak.
- Filter flag: regex `signup|token|otp|verif|rpc|claim|checkin|referral|captcha`.
- Helper: `REC_DUMP()` (JSON), `REC_SUMMARY()` (console.table), `copy(REC_DUMP())`.
- Chrome blokir paste → operator ketik `allow pasting` + Enter dulu.
- EXTENSION: sadap 2 tempat — (a) chrome://extensions → link "service worker" → paste di
  DevTools-nya; (b) popup → kanan → Inspect → paste. Fetch background jalan di (a).
- Telegram kepanjangan → kirim `__REC.filter(e=>e.flag)` aja.
- Dokumen operator nyampe di `/root/.hermes/cache/documents/doc_*_message.txt`.

## Apa yang kebaca (studi kasus Conso)
- Provider auth: JWT `amr:[{method:oauth}]` + `app_metadata.provider` → Google OAuth, bukan password.
- Row user dibuat DARI KLIEN: POST tabel `consousers` isi `{id, google_id}`; field reward di-set RLS trigger.
- RPC pattern: `claim_daily_mission{p_mission_id}` return angka = ZAP masuk (verifikasi: baca ulang row,
  `total_zaps` naik). `get_todays_mission_claims` = daftar mission ter-claim hari ini.
- Referral: `redeem_referral_code` → `boost_factor` naik (1→1.05) + `referred_by` terisi.
- Bonus code: `redeem_access_code` → 400 `invalid access code` = kode expired/salah (P0001).
- Tabel misi publik: GET `bonus_missions?active=eq.true` isi reward, kind, frequency, required_mentions.
- NOL captcha di request = signup email/password (GoTrue `signInWithPassword`, field
  `gotrue_meta_security.captcha_token` dikirim kosong) — hipotesis captcha dari bundle
  harus DIBUKTIKAN rekaman, jangan dijual sebagai fakta.

## Jebakan IP-filter (PENTING)
Key publishable yang HIDUP di browser operator bisa balas `Invalid API key` dari VPS —
bukan key mati, tapi server (Cloudflare/WAF) nyaring IP datacenter dengan pesan key-invalid.
Proxy residential dari pool bisa ikut ke-blok (rotasi IP ≠ IP-out browser operator).
Prosedur: minta operator buka `ipinfo.io/ip` (IP-out aslinya) → probe dengan IP/JWT yang
sama dulu sebelum nyimpulkan key mati. JWT dari rekaman cepat basi (exp ~jam) — minta yang fresh.
