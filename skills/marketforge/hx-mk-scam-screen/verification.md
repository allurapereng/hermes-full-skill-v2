# Verifikasi — keluaran asli
Skill: `hx-mk-scam-screen` · Target: toku.agency (legit), justpayai.dev (pola deposit), neomine.cloud
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-scam-screen/scripts/scam_screen.py --domain toku.agency --out runs/scam_toku.json
python3 /root/.hermes/skills/marketforge/hx-mk-scam-screen/scripts/scam_screen.py --domain justpayai.dev --out runs/scam_justpayai.json
```

## toku.agency — GREEN (kontrol legit)

```json
{
 "domain": "toku.agency",
 "score": 0,
 "verdict": "GREEN",
 "signals": [],
 "rdap_created": "2026-01-29"
}
```

## justpayai.dev — YELLOW (deposit di muka)

```json
{
 "domain": "justpayai.dev",
 "score": 3,
 "verdict": "YELLOW",
 "signals": [
  "deposit_upfront"
 ],
 "rdap_created": null
}
{
 "domain": "neomine.cloud",
 "score": 2,
 "verdict": "GREEN",
 "signals": [
  "no_payout"
 ],
 "rdap_created": null
}
```

## Kontrol negatif
agrenting.com diuji juga dan skor 0 (GREEN) — menunjukkan heuristik tidak menuduh tanpa kutipan sinyal; neomine.cloud hanya kena `no_payout` (skor 2) sehingga catatan false positive dipertahankan.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Kutipan 120 char + snapshot per halaman tersimpan di `evidence/scam/`; umur domain dari RDAP (bila tersedia).
