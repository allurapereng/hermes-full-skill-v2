---
name: web2-recon
description: "Use when starting web recon: subdomains, URLs, ports."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [recon, subdomain, ffuf, httpx, bug-bounty]
triggers:
  - "target web baru dan belum ada daftar subdomain atau URL hidup"
  - "perlu memetakan port non-standar dan endpoint API sebelum menguji"
  - "mencari secret atau endpoint tersembunyi di bundle JavaScript"
  - "menyusun daftar URL berprioritas untuk sesi hunting"
dependencies: [subfinder, httpx, ffuf, naabu]
metadata:
  hermes:
    category: claude-code-imports
    tags: [recon, subdomain, ffuf, attack-surface]
    related_skills: [web2-vuln-classes, hx-subdomain-takeover, security-arsenal]
---

# WEB2 RECON PIPELINE

Dari nol ke daftar URL berprioritas: enumerasi subdomain, probe host hidup, petakan port,
kumpulkan URL dan secret JavaScript, lalu berhenti bila target tidak menunjukkan permukaan berarti.

## When to use

- Memulai sesi pada domain yang belum dipetakan dan butuh daftar aset hidup.
- Sudah punya wildcard scope tetapi belum tahu host, port, atau endpoint mana yang layak diuji.
- Ingin menemukan endpoint API yang tidak terlihat dari halaman utama.
- Perlu memilih target berikutnya berdasarkan bukti (status, teknologi, jumlah form/login).
- **Bukan untuk:** pengujian kerentanan per kelas (pakai `web2-vuln-classes`); memeriksa takeover
  CNAME (pakai `hx-subdomain-takeover`); target di luar scope program.

## Langkah kerja

1. Tetapkan scope: domain akar, batas wildcard, dan larangan (rate, host pihak ketiga).
2. Enumerasi pasif dulu: `subfinder -d target.example -all -silent`, tambahkan Amass/CRT.sh untuk
   nama yang belum muncul. Simpan ke `/tmp/subs.txt`.
3. Probe hidup dan simpan metadata: `httpx -l /tmp/subs.txt -sc -title -tech-detect -o /tmp/live.txt`.
4. Kumpulkan URL: crawl (`katana`) dan riwayat (gau/wayback) lalu dedupe path dan parameter.
5. Fuzz direktori/API dengan `ffuf` setelah kalibrasi baseline: pakai `-ac` atau `-fc 404` dan
   bandingkan ukuran respons; jangan langsung menembak daftar besar.
6. Pindai port non-standar yang lazim (8080, 8443, 9200, 6379) dengan `naabu` pada host hidup.
7. Cari secret dan endpoint di JS: unduh bundle, grep pola `api_key`, `Authorization`, `token`,
   lalu validasi manual (jangan langsung pakai).
8. Terapkan aturan 5 menit: bila semua host 403/marketing, tanpa API, tanpa form/login, tanpa
   temuan medium/high dari nuclei — tinggalkan target dan pindah.

## Contoh

```bash
subfinder -d target.example -all -silent | sort -u > /tmp/subs.txt
httpx -l /tmp/subs.txt -sc -title -tech-detect -silent > /tmp/live.txt

# ffuf untuk direktori: kalibrasi otomatis + filter 404
ffuf -u "https://target.example/FUZZ" \
  -w /usr/share/seclists/Discovery/Web-Content/directory-list-2.3-small.txt \
  -mc 200,201,204,301,302,307,401,403 -ac -t 40 -o /tmp/ffuf-dirs.json

# port alternatif pada host hidup
awk '{print $1}' /tmp/live.txt | naabu -port 80,443,8080,8443,9200,6379 -silent
```

## Edge case

- **Wildcard DNS**: semua subdomain acak resolve; bandingkan respons panjang/status, bukan hanya DNS.
- **Scope drift**: CDN, SaaS, dan host pihak ketiga di luar scope; tandai dan jangan diuji.
- **Rate limit / 429**: turunkan thread, beri jeda, dan catat; jangan menambah beban.
- **Soft 404**: halaman error berstatus 200; kalibrasi dengan `-ac` atau bandingkan ukuran baseline.
- **Subdomain takeover**: CNAME menggantung dapat menunjuk layanan yang bisa diklaim; konfirmasi
  kepemilikan sebelum mengambil alih dan ikuti aturan program.
- **JS termodifikasi/bundel besar**: grep bisa menghasilkan false positive; validasi satu per satu.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Hormati batas rate program; hentikan scan bila memicu blokir.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan meng-upload hasil recon ke layanan publik; simpan lokal dan redaksi data sensitif.
- Catat perintah dan timestamp agar hasil bisa direproduksi.

## Kriteria selesai

- [ ] Daftar subdomain, host hidup, dan URL tersimpan dengan timestamp.
- [ ] Port non-standar yang relevan sudah dipindai pada host hidup.
- [ ] Minimal satu jalur endpoint/API atau JS ditemukan dan diverifikasi manual.
- [ ] Target diprioritaskan (ada/tidak ada permukaan) dengan alasan dari bukti.
- [ ] Tidak ada host di luar scope yang diuji.

## THE 5-MINUTE RULE

> If a target shows nothing interesting after 5 minutes of recon, move on. Don't burn hours on dead surface.

**5-minute kill signals:**
- All subdomains return 403 or static marketing pages
- No API endpoints visible in URLs
- No JavaScript bundles with interesting endpoint paths
- nuclei returns 0 medium/high findings
- No forms, no authentication, no user data

---

## DIRECTORY FUZZING

### ffuf — Standard Fuzzing

```bash
# Directory discovery on a live host
ffuf -u "https://target.com/FUZZ" \
     -w ~/wordlists/common.txt \
     -mc 200,201,204,301,302,307,401,403 \
     -ac \
     -t 40 \
     -o /tmp/ffuf-dirs.json

# API endpoint discovery
ffuf -u "https://target.com/api/FUZZ" \
     -w ~/wordlists/api-endpoints.txt \
     -mc 200,201,204,301,302 \
     -ac \
     -t 20

# IDOR fuzzing with authenticated request
# Create req.txt with Authorization: Bearer TOKEN
ffuf -request /tmp/req.txt \
     -request-proto https \
     -w <(seq 1 10000) \
     -fc 404 \
     -ac \
     -t 10
```

---

## PORT SCANNING (often skipped — don't skip)

```bash
# naabu — fast port scanner from ProjectDiscovery
# Finds non-standard ports: 8080, 8443, 3000, 8888, 9000, etc.
cat /tmp/live.txt | awk '{print $1}' | naabu -port 80,443,8080,8443,3000,4000,5000,8000,8888,9000,9090,9200,6379 -silent | tee /tmp/open-ports.txt

# Why this matters: admin panels, debug services, internal APIs often run on alt ports
# Example wins: :8080/actuator/env (Spring Boot), :9200/_cat/indices (Elasticsearch), :6379 (Redis)
```

## SECRET SCANNING IN JS BUNDLES

```bash
# trufflehog — high-signal secret detection with entropy analysis
# Scans JS files and git repos
pip install trufflehog3 2>/dev/null || true
trufflehog filesystem --only-verified recon/$TARGET/ 2>/dev/null

# SecretFinder — manual JS bundle scan (already in tools/)
source ~/tools/SecretFinder/.venv/bin/activate
cat /tmp/urls.txt | grep "\.js$" | head -100 | while read url; do
  python3 ~/tools/SecretFinder/SecretFinder.py -i "$url" -o cli 2>/dev/null
done
deactivate

# Quick grep for common patterns in downloaded JS
wget -q -r -l 1 -A "*.js" -P /tmp/js-files/ "https://$TARGET" 2>/dev/null
grep -rn "api_key\|apiKey\|client_secret\|access_token\|private_key\|AWS_SECRET\|AKIA" /tmp/js-files/ 2>/dev/null
```

## GITHUB DORKING FOR TARGET

```bash
# Search GitHub for hardcoded secrets before hunting the app
TARGET_ORG="TargetOrgName"  # Check their GitHub org

# Useful dorks (search on github.com):
# org:TARGET_ORG password
# org:TARGET_ORG api_key
# org:TARGET_ORG "Authorization: Bearer"
# org:TARGET_ORG .env
# org:TARGET_ORG "BEGIN RSA PRIVATE KEY"

# CLI with gh (GitHub CLI):
gh search code "api_key" --owner "$TARGET_ORG" --json path,repository 2>/dev/null | jq '.'
gh search code "password" --owner "$TARGET_ORG" --json path,repository 2>/dev/null | head -20

# GitDorker (if installed):
python3 ~/tools/GitDorker/GitDorker.py -t GITHUB_TOKEN -d ~/tools/GitDorker/Dorks/alldorksv3 -q "$TARGET" -org
```

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/source-disclosure-extraction.md` — SOURCE DISCLOSURE & EXTRACTION
- `references/tech-stack-detection-2-min.md` — TECH STACK DETECTION (2 min)
- `references/standard-recon-pipeline.md` — STANDARD RECON PIPELINE
- `references/attack-surface-triage.md` — ATTACK SURFACE TRIAGE

## Rujukan lanjutan

- `references/continuous-monitoring-setup.md`
- `references/30-minute-recon-protocol.md`
- `references/target-scoring-go-no-go.md`
- `references/setup-one-time.md`
- `references/js-analysis.md`

## Sumber

- `https://purplesec.org/knowledge-base/web-attacks/ffuf/cheatsheet/` — cheatsheet ffuf: filter status,
  ukuran respons, dan mode directory/API (dibuka 2026-12-21).
- `https://hacklido.com/blog/1359-my-complete-recon-workflow-for-bug-bounty-hunting-2025-edition` —
  alur recon bug bounty 2025 dan aturan berhenti (dibuka 2026-12-21).
- `https://www.phantomred.com/subdomain-recon-automation.html` — pipeline otomasi subdomain recon
  (dibuka 2026-12-21).
