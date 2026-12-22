# Langkah

## Langkah

### 1. Fondasi (sebelum menyentuh DB)

```bash
mkdir -p /root/<proyek>/{app,app/ui,tests,data,log}
cd /root/<proyek>
env -u PYTHONPATH -u VIRTUAL_ENV /usr/bin/python3 -m venv .venv     # WAJIB env -u (lihat jebakan)
env -u PYTHONPATH ./.venv/bin/pip -q install fastapi 'uvicorn[standard]' sse-starlette httpx \
    aiosqlite pydantic cryptography pycryptodome base58 mnemonic bip-utils
```

`bip-utils` **hanya untuk pembanding di tes**, bukan mesin utama — mesin utama ditulis sendiri supaya jalur
path/encoding eksplisit dan bisa diaudit. `pycryptodome` dipakai untuk `keccak` dan `RIPEMD160`,
`cryptography` untuk `Ed25519PrivateKey` dan `AESGCM`.

### 2. Modul derivasi murni + tes vektor resmi (gerbang mati)

`app/derive.py`: normalisasi NFKD+lowercase+spasi tunggal → validasi BIP39 dengan pesan spesifik (jumlah kata /
kata asing / checksum) → PBKDF2-HMAC-SHA512 2048, salt `mnemonic`+passphrase, 64 byte → master HMAC-SHA512
`Bitcoin seed` → CKDpriv per path. Fungsi `derive_dari_seed(seed, chain, index)` adalah SATU pintu.

Path & encoding yang WAJIB persis (tabel lengkap + contoh cara mengujinya: `references/derivasi-vektor.md`):
BTC 44/49/84/86 · ETH 60 · TRON 195 · SOL `m/44'/501'/i'/0'` (SLIP-0010 ed25519, semua hardened) · LTC 84/2.

Tes di `tests/test_derive.py` **wajib lulus sebelum menulis skema DB**: seed vektor PBKDF2, lima alamat BTC/ETH
vektor resmi, mode privkey, penolakan checksum/kata asing/jumlah kata, lalu **96 silang vs `bip-utils`**
(8 chain × 12 indeks). Silang inilah yang menangkap cacat taproot.

### 3. Skema & worker resume-safe

Tabel: `jobs` (enc_secret, fingerprint, status, max_index, gap_limit, batch_size) · `cursors(job,chain,path,next_index,exhausted)` ·
`addresses(… state, balance, attempts, next_try, UNIQUE(job,chain,path,idx))` · `events` (SSE) · SQLite WAL.

Loop worker (proses terpisah, **bukan** di proses web): ambil job `running` → susun cursor → fase A: derivasi batch di
`ProcessPoolExecutor` lalu `INSERT OR IGNORE` + majukan cursor **dalam satu commit** → fase B: periksa baris
`queued/unknown` yang `next_try<=now` → `unknown` dapat backoff 1→60 s + jitter, 6 percobaan, lalu diparkir & dilaporkan.
Mode `privkey` = alamat sama untuk semua index (set `max_index=1`), mode `xpub` = satu jalur BTC tanpa change.

### 4. Pemeriksa saldo berlapis

Provider per chain dengan semaphore + fallback berurutan; batch: BTC `blockchain.info/multiaddr` (fallback Esplora
`mempool.space`), ETH JSON-RPC batch `eth_getBalance`+`eth_getTransactionCount`, SOL `getMultipleAccounts`,
TRON `TronGrid /v1/accounts`, LTC `litecoinspace` Esplora. Saldo disimpan di satuan terkecil (satoshi/wei/lamport).
Klasifikasi: saldo>0 → `funded`; nonce/tx>0 → `used_empty`; selain itu `dead`; eksepsi → `unknown`.
Batas laju & bentuk batch: `references/provider-saldo-dan-batas.md`.

### 5. Panel (SSE, tanpa reload)

FastAPI: `POST /api/job` (rate limit 10/menit, token), `GET /api/job/{id}/snapshot`, `GET /api/job/{id}/stream`
(SSE dari tabel `events`), `kendali` (pause/resume/stop/concurrency/batch/gap), `export` CSV/JSON, `/healthz`.
Auth: satu token `APP_TOKEN` (cookie `ss` + `?t=` + header `x-token`), seed hanya tampil 4 kata + fingerprint.
UI: kartu hitungan, feed berwarna (`dead/used_empty/funded/unknown`), tabel funded dengan tautan explorer per chain
(mempool.space / etherscan / tronscan / solscan / blockchair), filter chain+status, pencarian, tombol ekspor.
**Base URL fetch diturunkan dari `location.pathname`** karena halaman dipasang di subpath — dan SEMUA jalur
(fetch, EventSource, tautan ekspor) memakai `BASE` itu, bukan `/api/...` absolut.

Worker menulis denyut (event `worker`) tiap ≤60 detik walau menganggur, dan `/healthz` menilai umur denyut — tanpa itu
panel melaporkan "worker-mati" padahal hanya tak ada job.

### 6. Deploy & bukti

`/etc/seedscope.env` 0600 (`APP_SECRET`, `APP_TOKEN`, `SCAN_CHANGE`, `PORT`); unit systemd `*-api` + `*-worker`
`Restart=always`; proksi panel memakai **streaming** (`X-Accel-Buffering: no`). Bila ada domain: nginx + certbot
`proxy_buffering off`.

Bukti yang wajib dikumpulkan sebelum melapor selesai (semua mudah, jangan dilewatkan):

1. `unittest tests.test_derive` → `OK`, dan uji 429 (`unknown`, attempts naik, `next_try` maju, lalu parkir).
2. `kill -9` worker di tengah → cursor lanjut, `COUNT(*) == COUNT(DISTINCT chain||path||idx)`, indeks rapat tanpa lubang.
3. `funded` nyata: privkey dompet yang memang bersaldo → baris muncul dengan provider `ok:<provider-kedua>`.
4. Tangkapan 1440 + 390 px lewat Playwright tanpa galat konsol, dan `0 luber`.
5. Rotasi sumber: paksa sumber ekstra gagal → baris tetap dinilai provider publik dan state cooldown mencatat kodenya
   (`references/rotasi-rpc.md`).

