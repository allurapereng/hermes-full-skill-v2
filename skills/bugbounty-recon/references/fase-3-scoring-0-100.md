## FASE 3 — Scoring (0-100)

| Kriteria | Maks | Panduan |
|---|---|---|
| Permukaan serangan | 25 | 15-25: >20 subdomain, API terbuka, panel admin · 5-14: 5-20 subdomain, 1-2 service · 0-4: statis |
| Stack rentan | 20 | 15-20: versi EOL/CVE, tanpa WAF/header · 5-14: modern tapi misconfig · 0-4: patched + WAF |
| Paparan data | 25 | 20-25: kredensial/API key/.git/db tanpa auth · 10-19: PII lewat API, IDOR · 0-9: aman |
| Kerumitan fungsional | 15 | 10-15: e-commerce, pembayaran, multi-role, CRUD kompleks · 5-9: auth sederhana · 0-4: landing |
| Sinyal vibe coding | 15 | 10-15: Supabase URL+anon key di frontend, auth client-side, tanpa RLS, API tanpa validasi · 5-9: RLS lemah · 0-4: backend solid |

Skor ini alat **prioritas**, bukan bukti. Skor tinggi ≠ ada bug; skor rendah ≠ tidak ada bug.

### Tier
| Tier | Skor | Aksi |
|---|---|---|
| S | 80-100 | Garap SEGERA (aktif, bila gate lulus) |
| A | 60-79 | Prioritas tinggi, pentest penuh |
| B | 40-59 | Sedang, pentest terfokus |
| C | 20-39 | Rendah, hanya pemindaian otomatis |
| - | 0-19 | BUANG |

### Auto-discard
Landing statis tanpa backend · tanpa auth/interaksi · di balik WAF tanpa origin terekspos · hanya info-disclosure/low · tidak publik · ToS melarang pengujian · di luar scope.

