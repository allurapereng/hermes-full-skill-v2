# PoW Faucet Mining + Per-IP Claim Limits

Kelas: faucet "proof-of-work" (bukan faucet HTTP biasa) di mana klien harus mining dulu
sebelum bisa klaim, dan limitnya dihitung **per-IP**, bukan per-alamat. Referensi ini
menutup: alur state-nya, cara menangkap session id yang benar, limit per-IP, dan
strategi proxy per-wallet.

## 1. Alur state yang benar (jangan klik Send langsung)

```
startSession (butuh Turnstile token)  ->  /mine/<sid>  ->  WS /ws/pow (argon2, difficulty)
  -> balance naik  ->  auto closeSession saat balance >= maxClaim
  -> status 'claimable'  ->  POST /api/claimReward  ->  QUEUED -> SENDING -> SENT (+tx)
```

- **Urutan wajib: tutup sesi DULU, baru `claimReward`.** Bot yang POST `claimReward`
tanpa sesi mining yang tertutup = order hampa, saldo tidak pernah masuk.
- Klaim sering TIDAK butuh captcha walau start butuh. Cek field config
`requiredForStart` vs `requiredForClaim` — jangan asumsikan keduanya sama.
- `GET /api/getFaucetConfig?cliver=<versi>` (versi diambil dari bundle) memberi:
`minClaim`, `maxClaim`, `requiredForStart`, `requiredForClaim`, `powTimeout`,
`idleTimeout`, batas hashrate, parameter argon2 (`m`, `t`, `p`), dan difficulty.
Semua ambang harus dibaca dari sini, jangan hardcode dari ingatan.
- Saldo < `minClaim` yang dipaksa stop = **hangus**, bukan ter-claim sebagian.

## 2. Menangkap session id: event browser, BUKAN tap JS

SPA PoW menyimpan referensi `fetch`/`XMLHttpRequest` SEBELUM skrip injeksi jalan, jadi
meng-override `window.fetch` dari luar **tidak pernah menangkap** respons `startSession`.
Gejalanya menipu: sesi benar-benar terbuka di server, tapi bot tidak tahu sid-nya → bot
pindah wallet → wallet berikutnya menutup sesi yang masih jalan → sesi itu mati dengan
`AMOUNT_TOO_LOW` dan cuma menyisa saldo receh.

**Aturan:** tangkap respons di lapisan browser, bukan di lapisan halaman.

```python
def make_capture(page):
    page.on("response", lambda r: CAPTURE.append(
        {"url": r.url, "t": time.time(), "body": safe_body(r)}) if "/api/" in r.url else None)

def read_capture(needle, since=0.0):
    for c in reversed(CAPTURE):
        if needle in c["url"] and c["t"] >= since and c["body"]:
            return c["body"]
    return None
```

Pasang `make_capture(page)` di SETIAP pembuatan page (helper `new_page(ctx)`), dan baca
respons dengan jendela waktu `since=t_click-1` supaya tidak kena respons lama.

## 3. Limit dihitung PER-IP, bukan per-wallet

Kode error yang muncul: `RECURRING_LIMIT` dengan pesan eksplisit, mis.
`"You already claimed 4 times in the last 24h."`

**Cara membuktikan bahwa hitungannya per-IP:** wallet yang BELUM PERNAH klaim tetap kena
pesan "already claimed N times". Kalau pesan itu muncul untuk alamat baru, kuotanya milik
IP/egress, bukan alamat.

Konsekuensi: **multi-wallet farming MUST have one distinct egress IP per wallet.**
Tanpa itu, walau 20 wallet, hanya sebanyak kuota-per-IP yang bisa klaim per 24 jam.

Limit kedua: `CONCURRENCY_LIMIT` ("Only 1 concurrent sessions allowed per IP").
- Jangan buka sesi baru selama sesi lain masih `running`. Tunggu sesi lama lepas
  (idle timeout) atau tutup dengan benar — **jangan pernah tutup paksa sesi milik wallet
  lain** (itu yang membunuh saldo mereka).
- Serialisasi per giliran: 1 wallet → 1 sesi → selesai → wallet berikut.

Logging: kalau bot cuma menyimpan KODE error (`failedCode`) dan membuang `failedReason`,
penyebab mustahil didiagnosis. Simpan body respons mentah (dipotong ~400 char) untuk
setiap kegagalan start — pesan server biasanya menyebut angka kuota dan jendela waktunya.

## 4. Proxy per-wallet: saring port yang bisa keluar dari VPS

Proxy list gratisan/berbayar umumnya listen di port tinggi (mis. `:3129`). Banyak provider
VPS membatasi outbound hanya ke 80/443/8080 → semua proxy itu TIMEOUT, padahal proxy-nya
hidup. Bedakan gejalanya:

| Gejala | Arti |
|---|---|
| `timeout` / `000` ke `proxy:3129` | paket di-drop provider — port tak diizinkan keluar |
| `connection refused` ke `proxy:80` | firewall lolos, tapi proxy tidak listen di port itu |
| `200` ke `proxy:80/443` | pakai proxy ini |

Jadi: saring kandidat ke port 80/443/8080 dulu, baru tes.

**Verifikasi IP egress, bukan cuma status 200.** Banyak entri list berbagi satu host:

```bash
timeout 10 curl -s -m 8 -x "http://$px" https://api.ipify.org
```

Buang proxy yang IP egress-nya duplikat — kuota per-IP tidak bertambah kalau IP-nya sama.
Tes massal: `xargs -P 30` dengan `-w "%{http_code}"` ke endpoint publik platform, simpan
yang 200.

## 5. Higiene rotasi proxy di dalam bot

- Simpan pool proxy yang SUDAH terverifikasi 200 + IP unik di satu file
  (`config/alive.txt`); normalisasi format ke `ip:port` (campur `http://ip:port` dan
  `ip:port` membuat blacklist tidak pernah cocok).
- Blacklist proxy yang mati saat dibuka ATAU saat `page.goto` timeout, lalu **ulangi wallet
  yang SAMA dengan proxy berikutnya** — jangan maju ke wallet lain (kalau maju, wallet itu
  tertinggal tanpa pernah dicoba).
- Batasi retry per wallet (mis. 3x) supaya tidak infinite loop saat semua proxy mati;
  reset blacklist kalau pool sehat habis (proxy gratisan bisa hidup lagi).
- Tutup context browser per wallet (`ctx.__exit__`) — Camoufox satu instance ~1.6GB RAM,
  tidak bisa jalan paralel di VPS kecil.

## 6. Verifikasi hasil: ambang TARGET, bukan ambang >0

Pre-check on-chain yang menandai `SUCCESS` begitu saldo `> 0` akan mengunci wallet yang
baru dapat 1 dari 10 unit sebagai "selesai". **Pakai ambang target penuh** (mis. 9.9 dari
10 dengan toleransi pembulatan), dan tandai status terpisah (`PARTIAL`) untuk yang kurang
supaya pass berikutnya menambang lagi.

Laporan ke operator = saldo on-chain yang dibaca ulang dari RPC, per wallet, dengan total.
HTTP 200 pada `claimReward` hanya berarti "masuk antrian" — bukan "dana masuk".

## 7. Jangan hardcode laju mining

Laju H/s tergantung core mesin dan jumlah worker. Ukur dari delta poll nyata, bukan dari
angka sesi lain. Kalau mau membandingkan dengan sesi operator (mis. 32 worker / 198 H/s),
bandingkan H/s per worker, bukan total.
