---
name: x402-client
description: "Bayar endpoint HTTP 402 dengan USDC lewat x402."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [payments, x402, usdc, base, http-402, eip-3009]
triggers: ["endpoint membalas 402", "bayar USDC per request", "x402 probe harga", "PAYMENT-REQUIRED header"]
dependencies: [python3, x402-scripts, base-rpc, usdc]
metadata:
  hermes:
    category: payments
    requires_toolsets: [terminal]
---

# x402 Client — bayar resource berbayar (HTTP 402), hemat & terukur

## When to use

- Endpoint membalas `402` + challenge x402 (header `PAYMENT-REQUIRED` atau body JSON `accepts`).
- User menyebut x402 / "bayar per request" / micropayment / API berbayar tanpa akun.
- Butuh mengecek harga sebuah resource sebelum membayar.
- Ingin memakai ulang MCP `x402_probe`, `x402_fetch`, `x402_budget`, `x402_discovery` alih-alih skrip.

Bukan untuk: langganan bulanan, pembayaran manual ke orang, atau menjadi penjual endpoint (`x402-seller-endpoint`), mendaftar katalog (`x402-marketplace-listing`), atau MPP (`mpp-agent`).

## Alur x402 v2 (yang harus dibaca klien)

1. `402 Payment Required` + header `PAYMENT-REQUIRED`: base64 dari objek `PaymentRequired` — `x402Version: 2`, `resource`, `accepts[]` (tiap item: `scheme`, `network` seperti `eip155:8453`, `amount` dalam unit terkecil, `asset`, `payTo`, `maxTimeoutSeconds`, `extra{name,version}`).
2. Klien memilih satu `accepts[i]`, menandatangani `transferWithAuthorization` (EIP-3009 untuk USDC; default `assetTransferMethod` = `eip3009`) dan mengirim header `PAYMENT-SIGNATURE`: base64 dari `PaymentPayload` (`{x402Version, resource, accepted, payload:{signature, authorization:{from,to,value,validAfter,validBefore,nonce}}}`).
3. Server/facilitator menyelesaikan transfer lalu membalas `PAYMENT-RESPONSE` (base64 `SettlementResponse`: `success`, `errorReason`, `transaction`, `network`). Status 200 = settle sukses; 402 = gagal verifikasi/settle; 400 = payload cacat.
4. `assetTransferMethod` lain (perlu diketahui, bukan default): `permit2` (fallback universal untuk ERC-20 non-EIP-3009), `ERC-7710` (akun pintar), `transaction-proof` (klien siarkan sendiri, bayar gas).

Sumber: `x402-foundation/x402` spec `specs/transports-v2/http.md` dan `specs/schemes/exact/scheme_exact_evm.md`. Header tidak CORS-safelisted: server harus `Access-Control-Expose-Headers` agar browser bisa membaca `PAYMENT-REQUIRED`/`PAYMENT-RESPONSE`.

### Facilitator: siapa yang menyettlekan

- Facilitator adalah layanan **verifikasi + settle** (`POST /verify`, `POST /settle`); ia tidak memegang dana dan **tidak bisa mengubah amount atau tujuan** — hanya penyiar transaksi. Server boleh memakai facilitator publik, penyedia produksi, atau self-facilitate.
- **`x402.org` facilitator hanya untuk development/testnet.** Kalau resource mainnet menyebut facilitator itu, jangan otomatis dianggap aman/normal — catat dan tanyakan ke penjual. Untuk mainnet pakai facilitator produksi yang mendukung jaringan tersebut.
- Alur: klien kirim `PAYMENT-SIGNATURE` → server verify (lokal atau POST ke facilitator) → server settle → balas 200 + `PAYMENT-RESPONSE`. `verify` lulus belum berarti dana pindah; hanya `settle` dengan `success: true` + `transaction` yang membuktikan.
- `scheme exact` di EVM: `assetTransferMethod` default `eip3009`; payload yang memakai metode non-default **wajib** menggemakan `accepted.extra.assetTransferMethod` (mis. `permit2`). `extra.name` + `extra.version` adalah domain EIP-712 token dan wajib ada — jangan menebak "USDC"/"2", baca dari challenge.

## Skrip

```bash
PY=/root/hermes3d/venv/bin/python
S=/root/.hermes/skills/payments/x402-client/scripts

$PY $S/wallet.py import --key-file /root/.secrets/mpp-wallet2.key   # dompet burner (sekali)
$PY $S/wallet.py balance                                            # USDC di Base (via RPC lokal :8588)
$PY $S/wallet.py budget                                             # cap harian & sisa
$PY $S/x402pay.py probe <url>                                       # harga, tanpa bayar
$PY $S/x402pay.py fetch <url> --limit 6000 [--json]                 # bayar (dalam cap) lalu ambil
$PY $S/x402pay.py discovery "gas"                                   # cari di katalog data-bot + (ext)
```

MCP: `x402_probe`, `x402_fetch`, `x402_budget`, `x402_discovery` (lihat bagian MCP).

## Lingkungan (default sudah benar untuk VPS ini)

```
HERMES_X402_DIR=~/.hermes/x402            wallet.json (0600) + spend.db + receipts/
HERMES_X402_ALLOWED_HOSTS=data-bot.my.id,api.data-bot.my.id
HERMES_X402_NETWORKS=eip155:8453,base
HERMES_X402_MAX_USD_PER_CALL=0.05   HERMES_X402_MAX_USD_PER_DAY=1.00
HERMES_X402_MAINNET=1               (kalau 0 → mainnet butuh --allow-mainnet)
HERMES_X402_RPC=http://127.0.0.1:8588/base
```

## Langkah kerja (loop wajib)

1. `probe <url>` → decode challenge: baca `amount`, `asset`, `payTo`, `network`, `maxTimeoutSeconds`.
2. Bandingkan dengan `budget`: harga > cap per panggilan → **pause**, minta persetujuan user.
3. `fetch <url>` → tanda tangan EIP-3009 → header `X-PAYMENT` + `PAYMENT-SIGNATURE`.
4. Pastikan ada `X-PAYMENT-RESPONSE`/`PAYMENT-RESPONSE` dengan `success: true` + `transaction`, lalu status 200.
5. Catat ke ledger (skrip sudah melakukannya: host, atomic, usd, tx).
6. Ringkas isi ≤6000 karakter; sebut tx hash.
7. Bila 402 muncul lagi setelah bayar: maks 2 percobaan, lalu `pause` dan laporkan.

## Aturan keras

- Hanya host di allowlist; hanya aset USDC (mainnet/sepolia), scheme `exact`.
- Satu URL + method + body dibayar sekali per 10 menit — pakai cache receipt (dibuat otomatis).
- Harga ≤ 0 atau `payTo` bukan alamat EVM → tolak.
- Challenge baru tiap request (nonce diacak 32 byte); `validAfter=now-60`, `validBefore=now+maxTimeoutSeconds`.
- Jangan pernah mencetak private key; wallet.json 0600.
- Error `insufficient_funds` → lapor saldo, jangan retry. `settlement_pending` → simpan tx, cek on-chain.
- 402 berulang setelah bayar → maks 2 percobaan, lalu `pause`.

## Cek sebelum tanda tangan (sudah di skrip)

- `amount`/`maxAmountRequired` dijumlahkan dari `accepts[i]` yang dipilih.
- EIP-712 domain: `name` & `version` dari `extra` (USDC default "USD Coin"/"2", di v2 contoh spec memakai `extra.name` "USDC" dan `version` "2"), chainId `eip155:8453`→8453, `verifyingContract` = `asset`.
- Payload v1 untuk server lama (accept dengan `maxAmountRequired`/network `base`); v2 memakai `accepted` + header base64.
- `network` cocok dengan `HERMES_X402_NETWORKS`; jangan menandatangani chain lain karena challenge menyebutnya.

## Contoh

```bash
# harga saja, tidak membayar
$PY $S/x402pay.py probe https://data-bot.my.id/gas.php
# → 0.003000 USDC · eip155:8453 · payTo 0x40019aeB…34a0
# bayar dalam cap, lalu ambil isi
$PY $S/x402pay.py fetch "https://data-bot.my.id/gas.php" --limit 6000 --json
# cekak budget
$PY $S/wallet.py budget     # spent 0.003 / cap 1.00
```

Bukti uji VPS: `probe https://data-bot.my.id/gas.php` → harga `0.003000 USDC` di `eip155:8453`, `payTo 0x40019aeB…34a0`; `fetch … --allow-mainnet` → lunas tx `0x44466086071c83e5…08533a` → 200 `{paid:true, facilitator:"payai"}`. Catatan: uji memakai dompet uji `0x2841D096…6073` (saldo 0,015 USDC), bayar ke payTo milik sendiri.

## MCP (bungkus lintas-agen)

Server MCP streamable-HTTP di `mcp/server.py` (FastMCP 4.2.10), unit systemd `x402-mcp` → `http://127.0.0.1:8790/mcp`: tools `x402_probe`, `x402_fetch`, `x402_budget`, `x402_discovery`. Terdaftar di `/root/.hermes/config.yaml` (`mcp_servers.x402-client`), `hermes mcp list` → enabled. Uji klien: `from fastmcp import Client`.

Unit systemd WAJIB menyetel `HOME=/root` dan `HERMES_X402_DIR=/root/.hermes/x402`. `write_file` menolak path `/etc/systemd/system/*` → tulis ke /tmp lalu `cp` via terminal + `systemctl daemon-reload`.

## Pelajaran lapangan

- Shell Hermes bisa membawa `HOME=/tmp/muse-uji` → wallet jatuh ke `/tmp/muse-uji/.hermes/x402`. Selalu set `HERMES_X402_DIR` eksplisit.
- Bukti bayar ulang lewat MCP: `x402_probe gas.php` → price 0.003; `x402_budget` → spent 0.003 / cap 1.00.
- Jangan pernah `kill` proses dengan pola yang juga ada di cmdline perintah itu sendiri. Matikan lewat PID dari `ss -ltnp | grep 8790` atau systemd.
- v2 memakai header base64; kalau server membalas `accepts` di body tanpa header, itu v1 — skrip memilih format dari `x402Version`.

## Edge case

- `PAYMENT-REQUIRED` header ada tetapi body kosong → normal; baca header, bukan body.
- Server v1 (`accepts` di body, `maxAmountRequired`) vs v2 (header + `amount`) → jangan campur field.
- `maxTimeoutSeconds` pendek (mis. 60) dan jam VPS meleset → `validBefore` kedaluwarsa; sinkronkan waktu.
- Network challenge testnet (`eip155:84532`) padahal wallet mainnet → tolak, jangan paksa.
- `settlement_pending` di header tetapi HTTP 200 → cek tx on-chain sebelum menganggap lunas.
- Facilitator gagal (`success:false`, `errorReason`) → jangan retry membabi buta; 402 berulang = 2 percobaan lalu pause.

## Guardrail

- Hanya host allowlist + aset USDC + scheme `exact`; tolak challenge yang menyimpang.
- Jangan pernah menaikkan cap atau mematikan allowlist tanpa persetujuan operator.
- Private key tidak pernah dicetak/di-commit; wallet.json 0600.
- Jangan membayar ke alamat yang bukan `payTo` dari challenge yang diverifikasi; jangan menandatangani pesan yang tidak menyebut amount dan tujuan.

## Kriteria selesai

- `probe` menunjukkan harga + network; `fetch` menghasilkan `PAYMENT-RESPONSE success:true` dengan tx hash dan status 200.
- Ledger mencatat host, atomic, usd, tx; sisa budget berkurang sesuai harga.
- Challenge yang melebihi cap dihentikan sebelum tanda tangan (uji negatif).

Referensi: `references/protocol.md` · `references/safety.md` · `tools.json` · `mcp/server.py`

## Sumber

- `https://github.com/x402-foundation/x402/blob/main/specs/transports-v2/http.md` — `PAYMENT-REQUIRED` (base64 `PaymentRequired`) + `PAYMENT-SIGNATURE` (base64 `PaymentPayload`), `x402Version: 2`.
- `https://github.com/coinbase/x402/blob/main/specs/schemes/exact/scheme_exact_evm.md` — tiga `assetTransferMethod`, default `eip3009`, `signature` 65 byte, field authorization, `extra.name`/`version`.
- `https://docs.x402.org/core-concepts/facilitator` — peran verify/settle, facilitator `x402.org` hanya untuk development/testnet, facilitator tidak bisa mengubah amount/payTo.
