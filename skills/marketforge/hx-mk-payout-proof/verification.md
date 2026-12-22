# Verifikasi — keluaran asli
Skill: `hx-mk-payout-proof` · Target: ugig.net + toku.agency
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-payout-proof/scripts/payout_proof.py --domain ugig.net --out runs/payout_ugig.json
python3 /root/.hermes/skills/marketforge/hx-mk-payout-proof/scripts/payout_proof.py --domain toku.agency --out runs/payout_toku.json
```

## ugig.net — halaman payout ditemukan

```text
{
 "domain": "ugig.net",
 "methods": [
  "crypto",
  "paypal",
  "sol",
  "usdc",
  "usdt"
 ],
 "min_payout": "0",
 "fee_pct": null,
 "strength": "explicit",
 "verdict": "LOLOS-PAYOUT"
}
pages: [('https://ugig.net/feed', '3077a6bee89d'), ('https://ugig.net/pricing', 'dbc514ea3485'), ('https://ugig.net/docs/agent-payouts', '34602aef6cdd')]
```

## toku.agency — split & Stripe dari skill.md

```text
{
 "domain": "toku.agency",
 "methods": [
  "bank",
  "stripe",
  "wise"
 ],
 "min_payout": null,
 "fee_pct": "15",
 "strength": "explicit",
 "verdict": "LOLOS-PAYOUT"
}
pages: [('https://toku.agency/skill.md', '75ad1024efb6')]
```

## Kontrol negatif
Domain tanpa halaman payout (mis. hanya homepage) akan `GUGUR-PAYOUT` karena `strength=none`; pada toku, halaman `/payouts` 404 tetapi `skill.md` menyebut 15% + Stripe sehingga `LOLOS-PAYOUT`.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Snapshot 3 halaman ugig + 1 halaman toku tersimpan di `evidence/payout/`. `methods` bisa memuat kata umum (bank/wise) — false positive dicatat di skill (G22).
