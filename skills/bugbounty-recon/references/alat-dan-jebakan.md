# Alat recon — keadaan NYATA di VPS ini (diukur 2026-12-14)

Jangan pernah menyuruh sesi berikutnya menjalankan biner yang tidak ada. Angka di bawah dari `command -v`.

## Ada
| Alat | Lokasi | Pakai untuk |
|---|---|---|
| `dig` / `host` / `nslookup` | /usr/bin | DNS pasif (A/AAAA/MX/TXT/CNAME/NS/SOA), TLS-RR |
| `masscan` | /usr/bin | port scan cepat — HANYA rentang milik sendiri/berizin tertulis |
| `curl` | /usr/bin | header, TLS, probe HTTP (UA browser agar tidak ditolak WAF) |
| `jq` | /usr/bin | merapikan JSON keluaran API program |
| `python3` | venv Hermes | mesin alat sendiri (stdlib: socket/ssl/http.client/asyncio) |
| `node` | /usr/bin | bundel JS, parser, SSR |
| `httpx` | HANYA di venv Hermes (`.../venv/bin/httpx`) | probe paralel; jangan panggil dari PATH biasa |

## TIDAK ADA (jangan disuruh)
`nmap`, `whois`, `subfinder`, `nuclei`, `ffuf`, `nikto`, `wafw00f`, `testssl.sh`, `gau`, `waybackurls`, `theHarvester`.

Pengganti yang sudah terbukti di mesin ini:
- **Subdomain pasif** → certspotter, rapiddns, urlscan, crt.name (crt.sh sering 502; crt.name gratis 100 req/hari/IP).
- **Probe HTTP massa** → skrip Python thread/asyncio sendiri (60 host ≈ 12 dtk), atau venv httpx.
- **Port scan** → `masscan` (pada rentang berizin) atau socket asyncio sendiri; `nmap` tidak ada.
- **TLS** → `ssl` stdlib / `openssl s_client`.
- **Fuzzing path** → loop Python + wordlist kecil + pembatas laju.
- **CVE/rule** → cari manual (NVD/OSV/GHSA); `nuclei` tidak ada.

## Gerbang anti-false-positive yang WAJIB dipakai sebelum menulis temuan
1. Baseline soft-404: ambil path acak dulu; tolak hasil yang kembar dengan baseline.
2. Tolak respons HTML/SPA ber-`<title>` untuk kelas "berkas sensitif".
3. NORMAL_PUBLIK (`/robots.txt`, `/sitemap.xml`, `/.well-known/security.txt`) tidak pernah jadi temuan.
4. Publik-by-design (firebase config, maps key, analytics) bukan temuan.
5. Baseline soft-404 harus **per-prefix** — catch-all `/api/*` umum terjadi.
6. Kandidat yang hilang saat diambil ulang = DIBATALKAN.

## Workspace di mesin ini
- `/root/bugbounty/` — `doctrine.py` (aturan R01-R21), `queue/`, `targets/<slug>/{scope.md,recon,findings,evidence}`, `tools/` (873 skrip), `forms/`
- `/root/scanpanel/data/izin.txt` — daftar CIDR yang boleh dipindai; CIDR di luar itu ditolak panel.
- `/root/.hermes/skills/security/` — playbook kelas serangan (`web-class-playbook`, `hajar-web`, `contract-poc-gate`)

## Larangan yang lahir dari insiden nyata
- **JANGAN** menjalankan rantai mass-scan bergaya `RPR/JEMBUT` (ekspansi /16 + `masscan --rate=100000`): itu milik pihak lain, efeknya abuse report Oracle → IP nullroute → semua bot operator mati.
- **JANGAN** `pkill -f` di VPS bersama (pernah memutus sesi lain) — matikan lewat PID.
- **JANGAN** memakai kredensial yang ditemukan untuk login ke pihak ketiga: cukup sidik jari (prefix+panjang+sha8) dan catat di ledger.
