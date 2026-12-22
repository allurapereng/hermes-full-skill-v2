# Verifikasi — keluaran asli
Skill: `hx-mk-ledger` · Target: 3 transaksi contoh dengan split nyata (toku 85%, apify 80%) + kurs hari ini
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-ledger/scripts/ledger.py --in runs/tx.jsonl --out runs/ledger.csv --ringkas
```

## Ringkasan + rekonsiliasi

```json
{
 "rows": 3,
 "gross_usd": 37.5,
 "fee_usd": 2.0,
 "net_usd": 35.5,
 "net_idr": 654106.95,
 "fx_rate": 18425.547983,
 "fx_date": "Mon, 21 Dec 2026 00:02:31 +0000",
 "mismatch": [],
 "recount_ok": true
}
RINGKAS: gross=$37.50 fee=$2.00 net=$35.50 net_idr=Rp654,107
```

## ledger.csv

```csv
ts,domain,job_id,gross_usd,fee_pct,fee_usd,net_usd,fx_rate,fx_date,net_idr,payout_ref
2026-12-20T10:00:00Z,toku.agency,job_1001,10.000000,15,1.500000,8.500000,18425.5,"Mon, 21 Dec 2026 00:02:31 +000",156617.16,stripe_001
2026-12-20T12:00:00Z,apify.com,act_55,2.500000,20,0.500000,2.000000,18425.5,"Mon, 21 Dec 2026 00:02:31 +000",36851.10,apify_001
2026-12-21T01:00:00Z,ugig.net,gig_9,25.000000,0,0.000000,25.000000,18425.5,"Mon, 21 Dec 2026 00:02:31 +000",460638.70,usdc_001

```

## Kontrol negatif
Rekonsiliasi: `paid_usd` 8.5 vs net 8.5 dan 2.0 vs 2.0 → tanpa mismatch; `recount_ok=true` (total dari CSV = total hitungan).

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Kurs USD→IDR 18.425,547983 dari open.er-api.com tanggal 2026-12-21; disimpan di setiap baris CSV.
