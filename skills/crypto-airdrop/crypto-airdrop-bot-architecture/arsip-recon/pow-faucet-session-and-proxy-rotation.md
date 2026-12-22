# PoW Faucet Session Flow + Proxy Rotation Per-IP

Kelas: faucet yang bayar lewat mining PoW (Argon2 via WS), bukan klik-klaim.
Contoh instance: QMS Testnet (`/root/qwap-bot/claim_mine.py`). Berlaku untuk faucet PoW lain.

## Alur sesi satu wallet (urutan WAJIB)

1. `GET /api/getFaucetConfig?cliver=X` -> `minClaim`/`maxClaim`, timeout sesi,
   `requiredForStart` (captcha di awal) & `requiredForClaim` (klaim bebas captcha),
   serta quota "N request per X jam per IP/alamat".
2. Solve Turnstile -> `POST /api/startSession {target, requestAmount, captchaToken}`
   -> `{status:'ok', session: <sid>}`.
3. Buka `/mine/<sid>` -> WS `/ws/pow` -> submit share -> poll status sesi (balance naik).
4. `balance >= maxClaim` -> sesi auto-close -> status `claimable` ->
   `POST /api/claimReward` (tanpa captcha kalau `requiredForClaim:false`) ->
   `QUEUED -> SENDING -> SENT` + tx hash.

**Tutup sesi DULU, baru claim.** Klik claim saat sesi masih `running` = gagal/ancur.

## Dua limit yang mematikan bot multi-wallet

- **CONCURRENCY_LIMIT** = "1 concurrent session per IP". Satu IP cuma boleh 1 sesi.
  Sesi lama mati sendiri via idle timeout (mis. 30 menit) atau powTimeout (mis. 2 jam).
- **RECURRING_LIMIT** = "You already claimed N times in the last Xh". Ini **PER-IP,
  bukan per-address**: wallet yang belum pernah klaim ikut kena kalau IP-nya habis.
  **Retry IP yang sama = sia-sia** - kejar dengan ganti IP (proxy) per wallet,
  lalu lanjut wallet berikut, jangan loop wallet yang sama.

Hitung kuota: `jumlah_IP x N klaim/IP/jam` = jatah harian. Pool proxy minimal
`ceil(wallet / N)` IP.

## Log pesan error server, jangan cuma kode

Bundle frontend TIDAK memuat arti error. Saat `startSession` balas
`{status:'failed'}` -> log **utuh** `failedCode` + `failedReason` (`json.dumps(body)`).
Kalau cuma nyimpan kode, diagnosa buta (kode `RECURRING_LIMIT` tanpa teks = tebak-tebak).

## Tangkap respon API di SPA: pakai event browser, BUKAN tap fetch

Monkey-patch `window.fetch`/tap JS sering GAGAL karena SPA menyimpan referensi `fetch`
sejak awal -> tap gak pernah kebaca walau request benar-benar terjadi (sesi kebuka di
server, bot gak tau sid-nya -> bot buka sesi lain -> kena concurrency). Pola benar di
Playwright/Camoufox:

```python
def make_capture(page):
    cap = []
    page.on("response", lambda r: cap.append(r) if ("startSession" in r.url or "claimReward" in r.url) else None)
    return cap
```

Pasang di **SETIAP** page/context yang dibuat (bukan cuma page pertama).

## Jangan tutup sesi milik wallet lain

Menutup paksa sesi aktif = sesi mati `AMOUNT_TOO_LOW` (reward parsial hangus).
Kalau resume sesi tersimpan (localStorage `powSessionStatus`) target-nya wallet lain ->
**tunggu sampai lepas** (poll), jangan di-close.

## Pipeline validasi proxy (wajib sebelum wiring ke bot)

1. **Filter port dulu** - VPS provider (mis. UpCloud) cuma buka outbound
   `80/443/8080`; list proxy port 3129/3128/10000 dst = timeout semua, BUKAN proxy
   mati. Saring kandidat ke port yang diizinkan sebelum tes.
2. **Tes ke endpoint target**: `curl -s -m 8 -x http://<px> -o /dev/null -w '%{http_code}'
   <faucet/api>` -> ambil yang `200`. Tes massal paralel (`xargs -P 30`) jangan per-1.
3. **Cek IP asli**: `curl -x http://<px> https://api.ipify.org` -> buang IP kembar
   (free proxy sering 1 IP dengerin banyak port).
4. **Pasang per wallet, 1 context per wallet**: `Camoufox(headless=False, geoip=False,
   proxy={"server": "http://h:p"})` -> localStorage bersih tiap wallet (sesi gak
   nyangkut lintas wallet), rotasi `proxies[i % len(proxies)]`.
5. Proxy gagal buka browser -> status `PROXY_FAIL`, **skip ke wallet berikut** (jangan
   retry terus - pool mati gak akan hidup sendiri).

## Pitfall perhitungan ETA

Jangan extrapolate ETA dari jumlah worker/hashrate teoritis - ukur dari polling balance
aktual sesi (`balance` per 15 detik). Rate sesungguhnya bisa beda 10x dari estimasi
worker x hashrate per worker.
