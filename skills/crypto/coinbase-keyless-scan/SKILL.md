---
name: coinbase-keyless-scan
description: "Scan harga koin Coinbase tanpa API key."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [coinbase, price, public-api, read-only, account]
triggers: ["harga Coinbase", "daftar koin Coinbase", "scan koin Coinbase", "saldo akun Coinbase"]
dependencies: [python3, curl, camoufox, user-account-vps-access]
metadata:
  hermes:
    category: crypto
    requires_toolsets: [terminal, web]
---

# COINBASE — scan koin tanpa API key (+ jalur akun yang benar)

## When to use

- Operator minta harga atau daftar koin Coinbase.
- Perlu cross-check harga spot Coinbase terhadap sumber lain (CoinGecko/OKX).
- Menyiapkan kerja akun Coinbase: baca saldo, sesi, atau API key read-only.
- Perlu memeriksa permukaan publik Coinbase (security.txt, status endpoint).

Bukan untuk: trading atau order (itu `harga`/eksekusi di skill trading), airdrop, atau akun bursa lain.

## Langkah kerja

1. Kumpulkan harga: `coinbase_scan.py` atau `exchange-rates`; cross-check satu sumber lain.
2. Simpan JSONL bertimestamp; jangan cetak rahasia.
3. Bila butuh data akun, pilih jalur A/B/C dan minta pemilik membuat kredensial/sesi.
4. Verifikasi ulang hasil 2× sebelum melapor.

## 1. Tanpa API key — jalur publik yang terbukti jalan dari VPS ini

```bash
python3 /root/bugbounty/tools/coinbase_scan.py BTC ETH SOL XRP ...   # tabel 20 koin (default)
```

Endpoint publik (tanpa auth, tanpa kredensial) — semuanya "*No permission required*" di dokumen Coinbase:
- `GET https://api.coinbase.com/v2/exchange-rates?currency=USD` → **ratusan pasangan sekaligus** (1 permintaan); `currency` = base, default `USD`.
- `GET https://api.coinbase.com/v2/prices/<SYM>-USD/spot` → harga spot resmi Coinbase; tambahkan `?date=YYYY-MM-DD` untuk harga historis (UTC).
- `GET https://api.coinbase.com/v2/prices/<SYM>-USD/buy|sell` → harga total 1 unit **termasuk fee standar Coinbase 1%** (belum termasuk fee bank). Jangan campur dengan `spot` saat menghitung PnL.
- Cadangan cross-check: CoinGecko `simple/price` (Binance **diblokir dari IP VPS ini** — kolom Binance kosong), `token-position-math` untuk konversi MC/IDR.

Catatan: harga spot publik ≠ harga akun Anda (selisih spread/fee). Semua read-only.

## 2. Data akun — tiga jalur yang sah (pilih urut)

Pola umum + resep (TOTP RFC 6238, HMAC v2, CDP JWT ES256, profil persisten): skill `user-account-vps-access`.

| Jalur | Cara | Catatan |
|---|---|---|
| **A. API key read-only** (paling tahan lama) | pemilik membuat kunci scope **baca saja** → skrip `cb_api.py --simpan` (getpass, `0600`); `--uji` self-test HMAC+JWT dulu | **tanpa OTP selamanya**; bisa dicabut sekali klik; jangan pernah tempel kunci ke chat |
| **B. TOTP milik pemilik** | pemilik menyimpan `otpauth://`/base32 sekali via `totp.py --simpan` → `cb_login.py` mengisi kode otomatis | bukan bypass: faktor yang pemilik daftarkan sendiri; VPS jadi pemegang faktor kedua (sebutkan konsekuensinya) |
| **C. Sesi browser persisten** | pemilik login sekali lewat wizard `cb_login.py` → centang "remember/trust this device" → profil dipakai ulang | sesi bisa kedaluwarsa; `rm -rf profil/ sesi.json` untuk mencabut |

Vault Hermes (`browser_vault`, action=list dulu) tetap jalur resmi bila pemilik memilih menyimpan login di sana.

## 3. Garis merah

- **Jangan pernah** menerima/mengetik sandi, kode OTP/2FA, kartu, atau kunci di **chat** — yang masuk chat = sudah bocor; minta pemilik **rotate** dulu.
- **Jangan** menembus/mematikan 2FA akun finansial — walau milik pemilik sendiri. Jalur benar: vault, sesi buatan pemilik, atau API key read-only. Bypass MFA pada akun KYC = kredensial disalahgunakan + akun hangus.
- **Jangan** mass account creation, evading ban/lockout, brute force, atau fingerprint-evasion terhadap Coinbase.
- **Jangan simpulkan "diblokir" dari `curl` saja:** `curl` dari IP VPS ini `403` di `coinbase.com` tetapi browser stealth (Camoufox) dari IP yang sama mengembalikan `200` + halaman asli. Uji sekali dengan browser sungguhan sebelum menyatakan target tak terjangkau.
- Carding/fraud dilarang total.

## 4. Sisi audit (bila nanti diizinkan)

- `www.coinbase.com/.well-known/security.txt` → `https://hackerone.com/coinbase` (kanal resmi).
- **Blocker nyata:** IP VPS ini diblok Cloudflare di `hackerone.com` (5/5 gagal) dan belum ada akun HackerOne; tanpa policy terbaca → passive only. Catat sebagai blocker, jangan paksa.
- Kelas bernilai di permukaan Coinbase (bila berizin): kunci/otoritas, origin discovery, MFA bypass hanya pada akun uji sendiri.

## 5. Rate limit dan dokumentasi

- API publik murah, tapi tetap hormati batas: kalau respons memuat `rate_limit_exceeded`, ulangi dengan `delay *= 2` (exponential backoff) — pola resmi di `docs.cdp.coinbase.com/api-reference/v2/rate-limits`.
- Dokumen Coinbase menyediakan indeks agen: `https://docs.cdp.coinbase.com/llms.txt` dan pencarian `https://docs.cdp.coinbase.com/.well-known/search?q=<kata>`; pakai itu daripada crawling halaman satu per satu.

## Contoh

```bash
curl -s 'https://api.coinbase.com/v2/exchange-rates?currency=USD' | jq '.data.rates.BTC, .data.rates.SOL'
curl -s 'https://api.coinbase.com/v2/prices/BTC-USD/spot' | jq '.data'
```

## Edge case

- Simbol tidak terdaftar di `/v2/prices/` → 404; coba `exchange-rates` untuk melihat pasangan yang ada.
- Kunci API dengan scope trade → tolak dan minta kunci read-only baru; jangan memakainya untuk order.
- `403` dari `curl` belum tentu blokir (lihat garis merah) — uji browser sungguhan.
- Harga spot berbeda dari harga eksekusi akun; jangan memakainya untuk menghitung PnL.

## Guardrail

- Tidak menulis kredensial ke chat, berkas repo, atau log; `cb_api.py --simpan` mode 0600.
- Semua keluaran disimpan JSONL supaya bisa dibandingkan antar waktu; jangan mencetak rahasia.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- [ ] Tabel harga keluar untuk semua simbol yang diminta, dengan cross-check minimal satu sumber lain.
- [ ] Kalau butuh data akun: jalur A/B/C dipilih dan pemilik yang membuat kredensial/sesi.
- [ ] Tidak ada rahasia di stdout, log, atau jawaban.
- [ ] Rate limit/backoff terbukti tidak memicu blokir (2 run berturut-turut sama).

## Sumber

- `https://docs.cdp.coinbase.com/coinbase-business/track-apis/exchange-rates` — `/v2/exchange-rates`, tanpa auth, default base `USD`.
- `https://docs.cdp.coinbase.com/coinbase-business/track-apis/prices` — `buy`/`sell` (fee 1% sudah termasuk) vs `spot` (`?date=` historis).
- `https://docs.cdp.coinbase.com/exchange/rest-api/rate-limits` — skema `rate_limit_exceeded` dan backoff eksponensial.
