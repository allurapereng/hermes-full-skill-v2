# Verifikasi — keluaran asli
Skill: `hx-mk-report` · Target: 3 baris kandidat hasil Tahap A (2 lolos, 1 gugur)
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-report/scripts/report.py --data runs/kandidat_report.jsonl --out runs/report_bagian.md
```

## Keluaran asli

```text
## Statistik

- kandidat: 3
- lolos: 2 (auto=1, semi=1, manual=0)
- gugur: 1 · pending: 0
- gugur per gate: LIVENESS=1
- OTOMATIS-PENUH: 1

## TEMUAN (lolos)

| domain | model | fee | minimum | metode payout | ID | mode | skor | bukti |
|---|---|---|---|---|---|---|---|---|
| ugig.net | gig marketplace | - | 0 | USDC/PayPal | GO | auto | 8 | evidence/payout/ugig.net__docs-agent-payouts.html |
| toku.agency | agent marketplace | 15% | - | Stripe | USDC | semi | 7 | evidence/payout/toku.agency__skill-md.html |

## GUGUR

...
file: runs/report_bagian.md
```

## Kontrol negatif
Jumlah lolos+gugur+pending = total (assert di skrip); jika tidak konsisten skrip berhenti `SystemExit`.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
OTOMATIS-PENUH dihitung hanya dari `mode=auto` (1 dari 2 lolos pada data contoh).
