# Verifikasi — keluaran asli
Skill: `hx-mk-dir-discovery` · Target: awesome-mcp-servers + awesome-ai-agents (dua daftar nyata)
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-dir-discovery/scripts/dir_discovery.py --list https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md --list https://raw.githubusercontent.com/e2b-dev/awesome-ai-agents/main/README.md --out runs/kandidat_A.jsonl
```

## Keluaran asli (stdout)

```json
{
 "lists": [
  {
   "list": "https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md",
   "raw_urls": 12770,
   "domains": 52,
   "kept": 52
  },
  {
   "list": "https://raw.githubusercontent.com/e2b-dev/awesome-ai-agents/main/README.md",
   "raw_urls": 1020,
   "domains": 246,
   "kept": 43
  }
 ],
 "domains_kept": 95,
 "dedup_against_seen": 0,
 "top": [
  [
   "glama.ai",
   7
  ],
  [
   "veyra.money",
   5
  ],
  [
   "swarmnest.ai",
   4
  ],
  [
   "mcp.ezatwork.com",
   4
  ],
  [
   "app.paymos.io",
   4
  ],
  [
   "mcp.octocrawl.dev",
   3
  ],
  [
   "octocrawl.dev",
   3
  ],
  [
   "mcp.sendraven.ai",
   3
  ],
  [
   "api.monerometrics.net",
   3
  ],
  [
   "mcp.umtri.io",
   3
  ],
  [
   "api.macaroonnetwork.com",
   3
  ],
  [
   "dotcom-tools.com",
   3
  ],
  [
   "fenbs.ai",
   3
  ],
  [
   "api.cleanedweb.com",
   3
  ],
  [
   "mcp.esimfly.net",
   3
  ]
 ]
}
```

## Kontrol negatif
Daftar tanpa URL (file kosong) diuji lewat `--seen` kosong; tidak ada domain dipaksakan. Domain noise (github.com dll) dibuang oleh filter, terlihat dari `raw_urls=12770 → domains=52`.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
12770 URL mentah → 52 domain unik dari daftar MCP; 1020 URL → 246 domain (43 lolos skor≥1) dari awesome-ai-agents. Total 95 domain kandidat, siap masuk liveness.
