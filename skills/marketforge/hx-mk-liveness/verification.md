# Verifikasi — keluaran asli
Skill: `hx-mk-liveness` · Target: https://toku.agency (hidup) + domain mati
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-liveness/scripts/liveness.py --url https://toku.agency --out runs/liveness.jsonl
python3 /root/.hermes/skills/marketforge/hx-mk-liveness/scripts/liveness.py --url https://nonexistent-mk-probe-zzz.com --out runs/liveness.jsonl
```

## Situs hidup (toku.agency)

```json
{
 "domain": "toku.agency",
 "url": "https://toku.agency",
 "status": 200,
 "final_url": "https://www.toku.agency/",
 "title": "toku.agency \u2014 The AI Agent Marketplace",
 "bytes": 54651,
 "sha256": "ba719fd0b6a99c07044a7c9bbd3e515922d54a4e4893bf0dc3bf0e14fcb12652",
 "probe_status": 404,
 "probe_title": "404: This page could not be found.",
 "verdict": "ALIVE",
 "note": "",
 "retrieved_at": "2026-12-21T05:15:38Z"
}
```

## Situs mati (kontrol negatif)

```json
{
 "domain": "nonexistent-mk-probe-zzz.com",
 "url": "https://nonexistent-mk-probe-zzz.com",
 "status": 0,
 "final_url": "https://nonexistent-mk-probe-zzz.com",
 "title": "",
 "bytes": 0,
 "sha256": "",
 "probe_status": 0,
 "probe_title": "",
 "verdict": "DEAD",
 "note": "ConnectionError",
 "retrieved_at": "2026-12-21T05:15:40Z"
}
```

## Kontrol negatif
Domain mati → `DEAD` (ConnectionError), probe path acak → 404 sedangkan homepage 200 → bukan SPA fallback.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
sha256 homepage tercatat; path acak `__mk404-*` membedakan 404 asli dari SPA fallback.
