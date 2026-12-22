# Protokol x402 — catatan v1 + v2 (audit 18 Des 2026)

Sumber kanonik: **https://github.com/x402-foundation/x402** (klon lokal: /root/skill-import/x402-spec).
`coinbase/x402` sekarang hanya penunjuk — README-nya menyatakan repo pindah ke foundation. Tutorial lama
yang menunjuk coinbase/x402 masih bisa jalan tapi bukan sumber kebenaran.

## Alur

```
GET resource
 → 402 + (header PAYMENT-REQUIRED base64 PaymentRequired) dan/atau body JSON {accepts:[…]}
 → pilih accepts[] yang cocok (scheme exact, network allowlist, asset USDC)
 → tanda tangani EIP-712 TransferWithAuthorization (EIP-3009)
 → ulangi request + header X-PAYMENT / PAYMENT-SIGNATURE (base64 PaymentPayload)
 → 200 + header X-PAYMENT-RESPONSE / PAYMENT-RESPONSE (base64 SettleResponse)
```

## v1 (dipakai server data-bot.my.id — body)

Body 402: `x402Version:1`, `accepts[]` berisi `scheme:"exact"`, `network:"base"`,
`maxAmountRequired:"3000"` (unit atomik, USDC 6 desimal), `asset`, `payTo`, `maxTimeoutSeconds`,
`resource`, `description`, `extra`.
Payload: `{"x402Version":1,"scheme":"exact","network":"base","payload":{"signature":"0x…","authorization":{from,to,value,validAfter,validBefore,nonce}}}` → base64 → header `X-PAYMENT`.
Server kita menerima `X-PAYMENT` atau `PAYMENT-SIGNATURE`.

## v2 (foundation)

- Challenge ada di header `PAYMENT-REQUIRED` (base64 JSON `PaymentRequired`) + tetap di body.
- `accepts[]` memakai `amount` (bukan `maxAmountRequired`), `network: "eip155:8453"`.
- Payload: `{"x402Version":2,"accepted":{…objek yang dipilih…},"payload":{signature, authorization}}`.
- Network: `eip155:8453` Base, `eip155:84532` Base Sepolia.
- Header yang dipakai SDK: `PAYMENT-SIGNATURE`, `PAYMENT-REQUIRED`, `PAYMENT-RESPONSE`.
  (server kita mengirim `PAYMENT-REQUIRED` v2 juga — lihat lib-x402.php)

## Domain EIP-712 (USDC)

`name`/`version` dari `extra` (mainnet USDC: "USD Coin"/"2"; beberapa challenge memakai "USDC"),
`chainId` dari network, `verifyingContract` = alamat kontrak USDC.
Salah salah-satu → `invalid_exact_evm_payload_signature`.

Kontrak USDC: Base `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`,
Sepolia `0x036CbD53842c5426634e7929541eC2318f3dCF7e`.

## Kesalahan yang mungkin

`insufficient_funds`, `invalid_exact_evm_payload_signature`, `invalid_exact_evm_payload_authorization_valid_before`,
`invalid_network`, `unsupported_scheme`, `settlement_pending`.

## Fasilitator & discovery

- `x402.org/facilitator` → **404** saat diperiksa 18 Des 2026; jangan hardcode URL contoh itu.
  Server kita memakai antrean fasilitator sendiri (payai, cdp) — lihat `lib-x402.php`.
- Discovery publik: Coinbase Bazaar `https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources` (butuh header sesuai kebijakan akses setempat),
  atau katalog sendiri `https://data-bot.my.id/katalog.json`.

## SDK resmi

`pip install "x402[httpx,evm]"` → x402 **2.31.0** terpasang di /root/hermes3d/venv.
`from x402 import x402ClientSync; from x402.mechanisms.evm.exact import ExactEvmScheme` +
`x402.mechanisms.evm.signers.EthAccountSigner(account)`.
Skrip skill ini sengaja tetap menandatangani manual (tanpa ketergantungan SDK) supaya v1 server kita juga
tertangani; SDK tersedia kalau perlu klien v2 penuh (batch/multichain).
