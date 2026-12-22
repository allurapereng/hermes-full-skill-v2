## FASE 2 — Recon

### 2.1 Pasif `[PASIF]` — wajib lengkap sebelum aktif
- Query API program (scope, gerbang poin, biaya submit, max bounty)
- Subdomain enumerasi pasif (ct logs, crt.name, certspotter, rapiddns, urlscan)
- DNS: A, AAAA, MX, TXT, CNAME, NS, SOA
- Wayback/arsip + daftar URL historis
- Analisa JS: endpoint hardcoded, kunci bocor (HANYA sidik jari, jangan dipakai)
- `.git`, `.env`, config terbuka — lewat gerbang anti-FP dulu
- Enumerasi penyimpanan cloud (bucket) — hanya laporan-milik-sendiri/publik-by-design
- Fingerprint stack (header, X-Powered-By, cookie, bundel, error page)
- robots/sitemap/security.txt, well-known
- Catatan: `dig`, `host`, `nslookup`, `curl`, `masscan` ADA di VPS ini; `whois`, `nmap`, `subfinder`, `nuclei`, `ffuf`, `nikto`, `wafw00f`, `gau`, `theHarvester` TIDAK. Detail + pengganti stdlib: `references/alat-dan-jebakan.md`.

### 2.2 Aktif `[AKTIF]` — hanya setelah FASE 0 lulus
- DNS brute + filter httpx (atau pengganti Python; `httpx` hanya ada dalam venv Hermes)
- Port scan ringan pada aset in-scope (top port), bukan seluruh rentang
- Deteksi service/versi + TLS
- VHost/path discovery terukur dengan wordlist kecil
- Penemuan API (swagger/openapi/graphql/common)
- Header keamanan, WAF fingerprint, redirect, CORS
- Enumerasi HTTP verb

### 2.3 Analisa kandidat kerentanan
SQLi, XSS, auth bypass, IDOR/BOLA, SSRF, CORS berkredensial, open redirect, unggah berkas, bisnis logika, deserialisasi, kebocoran lewat cache.

Setiap kandidat WAJIB lewat: stabil 3x · kontrol negatif se-kelas · kehilangan terukur. Belum lulus = label `kandidat`, tetap dilaporkan.

