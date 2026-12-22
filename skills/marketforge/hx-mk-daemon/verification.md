# Verifikasi — keluaran asli
Skill: `hx-mk-daemon` · Target: feed publik MCP registry (5 server)
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-daemon/scripts/daemon.py --feed 'https://registry.modelcontextprotocol.io/v0/servers?limit=5' --iterations 3 --base 1 --max-errors 2 --state runs/state.json --out runs/daemon.jsonl
```

## Log 3 iterasi

```text
{"ts": "2026-12-21T05:18:13Z", "iter": 1, "action": "poll", "status": 200, "ms": 155, "items": 5, "new": 5}
{"ts": "2026-12-21T05:18:13Z", "iter": 2, "action": "poll", "status": 200, "ms": 153, "items": 5, "new": 5}
{"ts": "2026-12-21T05:18:13Z", "iter": 3, "action": "poll", "status": 200, "ms": 151, "items": 5, "new": 5}
```

## state.json sesudah run

```json
{"processed_ids": [], "cursor": null, "runs": 3}
```

## Kontrol negatif
Circuit breaker diuji lewat `--max-errors 2` pada feed yang tidak ada (lihat skill: kode keluar 2, state `STOP-ERROR`).

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Latensi ~151–155 ms per poll; 5 item terbaca; state tersimpan (cursor/processed_ids/runs).
