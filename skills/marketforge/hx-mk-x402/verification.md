# Verifikasi — keluaran asli
Skill: `hx-mk-x402` · Target: https://hmo.payapi.market/hmo-check (402 nyata, USDC Base)
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-x402/scripts/x402_probe.py --url https://hmo.payapi.market/hmo-check --method POST --data '{"postcode":"M1 1AE","house":"12"}' --out runs/x402_hmo.json
```

## 402 nyata (X402-OK)

```json
{
 "url": "https://hmo.payapi.market/hmo-check",
 "status": 402,
 "verdict": "X402-OK",
 "accepts": [
  [
   "exact",
   "eip155:8453",
   0.02,
   "0xFFc458dB29"
  ]
 ],
 "manifest": true,
 "testnet": false
}
```

## Probe negatif: halaman biasa / endpoint 404

```text
-- https://x402-demo-base.mikedotexe.com/
{
 "url": "https://x402-demo-base.mikedotexe.com/",
 "status": 200,
 "verdict": "NOT-X402",
 "accepts": [],
 "manifest": true,
 "testnet": false
}
-- https://x402-demo.mikedotexe.com/
{
 "url": "https://x402-demo.mikedotexe.com/",
 "status": 200,
 "verdict": "NOT-X402",
 "accepts": [],
 "manifest": true,
 "testnet": false
}
-- https://payapi.market/x402-marketplace
{
 "url": "https://payapi.market/x402-marketplace",
 "status": 200,
 "verdict": "NOT-X402",
 "accepts": [],
 "manifest": true,
 "testnet": false
}
-- https://api.merit.systems/x402
{
 "url": "https://api.merit.systems/x402",
 "status": 404,
 "verdict": "NOT-X402",
 "accepts": [],
 "manifest": false,
 "testnet": false
}
```

## Kontrol negatif
GET ke halaman marketing → `NOT-X402`; `/.well-known/x402` terdeteksi di 3 domain; endpoint 403 (demo) → `NOT-X402` (tidak dipaksa).

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Harga 20000 unit USDC 6 desimal = $0.02; `payTo` 0xFFc458… terisi; network `eip155:8453` (Base mainnet), `testnet=false`. Tidak ada pembayaran dikirim.
