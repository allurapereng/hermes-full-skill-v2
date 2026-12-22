# Verifikasi — keluaran asli
Skill: `hx-mk-id-eligibility` · Target: toku.agency (Stripe) + ugig.net (kripto/PayPal)
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-id-eligibility/scripts/id_eligibility.py --methods stripe,usdc
python3 /root/.hermes/skills/marketforge/hx-mk-id-eligibility/scripts/id_eligibility.py --methods crypto-other,paypal,unknown --json
```

## toku — Stripe NO-DIRECT, USDC GO-CRYPTO

```text
usdc         GO-CRYPTO  Alamat EVM milik sendiri; jual USDC di Pintu/Indodax ke IDR (KYC bursa saat jual).
stripe       NO-DIRECT  Indonesia bukan negara akun Stripe; pakai entitas LN atau rail lain.
JALUR TERPENDEK: usdc | KYC: True | as_of: 2026-12-21
```

## ugig — kripto/PayPal/unknown (JSON)

```json
{
 "methods": [
  {
   "verdict": "GO-CRYPTO",
   "kyc": false,
   "note": "SOL/ETH/USDT: dompet sendiri lalu jual di bursa lokal.",
   "source": "https://www.indodax.com/",
   "method": "crypto-other"
  },
  {
   "verdict": "GO-KYC",
   "kyc": true,
   "note": "Akun PayPal ID bisa terima lalu tarik ke bank lokal; batas tergantung verifikasi.",
   "source": "https://developer.paypal.com/docs/api/payouts/",
   "method": "paypal"
  },
  {
   "verdict": "UNKNOWN",
   "kyc": false,
   "note": "Rail belum dikenal; baca halaman payout target.",
   "source": "",
   "method": "unknown"
  }
 ],
 "jalur_terpendek": "crypto-other",
 "kyc_needed": true,
 "as_of": "2026-12-21",
 "sources": [
  "https://stripe.com/global",
  "https://docs.stripe.com/connect/cross-border-payouts",
  "https://wise.com/us/send-money/send-money-to-indonesia",
  "https://developer.paypal.com/docs/api/payouts/",
  "https://pintu.co.id/blog/tutorial/cara-jual-beli-usdc-dan-menukarnya-ke-rupiah",
  "https://www.indodax.com/"
 ]
}
```

## Kontrol negatif
Rail tak dikenal → `UNKNOWN`, tidak dipaksa jadi GO; `jalur_terpendek` = `NONE` bila tidak ada rail layak.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Tabel aturan di `scripts/id_rules.json` mencantumkan `as_of` dan URL sumber resmi per rail.
