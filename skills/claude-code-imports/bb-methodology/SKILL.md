---
name: bb-methodology
description: "Use when starting a bug bounty hunting session."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [bug-bounty, methodology, workflow, triage, mindset]
triggers:
  - "memulai sesi hunting bug bounty, perlu urutan fase"
  - "sudah stuck dan butuh aturan rotasi/berhenti"
  - "ingin menentukan target atau kelas berikutnya dari temuan"
  - "menyusun catatan sesi dan checklist penutup"
dependencies: [subfinder, httpx, ffuf, nuclei]
metadata:
  hermes:
    category: claude-code-imports
    tags: [bug-bounty, methodology, workflow]
    related_skills: [bug-bounty, web2-vuln-classes, web2-recon]
---

# Bug Bounty Methodology: Workflow + Mindset

## When to use

Use when starting a bug bounty hunting session and you need the phase order, the rotation clock, and the routing to the right tool/skill.

Master orchestrator for hunting sessions. Combines the 5-phase non-linear workflow with the critical thinking framework that separates top 1% hunters from the rest.

- Sesi baru: butuh urutan scope → recon → mapping → testing → validation → reporting.
- Sudah 20+ menit di satu aset tanpa sinyal; butuh aturan berhenti.
- Bingung memilih tool berikutnya menurut fase.
- Perlu memutuskan kapan kembali ke recon/mapping setelah menemukan endpoint baru.

**Bukan untuk:** menjalankan satu kelas bug (pakai skill kelasnya/`web2-vuln-classes`); pipeline lengkap dengan template laporan (pakai `bug-bounty`); mengurus payout/ekskalasi program (pakai `bug-bounty-disclosure`); target yang belum dipilih (mulai dari penelusuran program).

---

## 6 fase dengan satu keluaran per fase

Dari metodologi 2026 (securityelites): tiap fase harus menghasilkan satu artefak sebelum lanjut.

| Fase | Keluaran wajib |
|---|---|
| Scope | daftar aset yang diizinkan + aturan (rate, larangan) |
| Recon | daftar host menjanjikan (bukan semua subdomain) |
| Mapping | fitur, peran, endpoint tercatat |
| Testing | satu dugaan bug + kasus uji |
| Validation | bukti aman dampak nyata (minimal, bisa diulang) |
| Reporting | laporan jelas dan terscope |

Loop, bukan garis lurus: kembali ke recon/mapping setelah tiap submission atau saat target buntu.

## PART 3: NAVIGATION & TIMING

### Non-Linear Navigation Quick Reference

| I'm stuck because... | Go to... |
|----------------------|----------|
| Can't find any subdomains | Phase 1: Try different recon sources, Google Dorks |
| Found subdomain but don't know what to test | Phase 2: Map the app, download JS, understand auth |
| Testing but nothing works | Phase 3: Switch vuln class (20-min rotation rule) |
| Found a bug but impact is low | Phase 4: Escalation paths or gadget chaining |
| WAF/CSP/403 blocking my payload | `/bypass-403` → fingerprint WAF → `waf_encoder.py` variants → kill if 5 min spent (403 even after `/bypass-403` + WAF fingerprint + `waf_encoder.py` variants) |
| Been stuck for 45 min on one param | STOP. Rabbit hole. Move to next endpoint. |
| New API endpoint discovered during testing | Return to Phase 2: map it before attacking |
| Found one bug | A->B signal: same dev made more mistakes. Hunt 20 min for siblings. |

### 20-Minute Rotation Clock

Every 20 minutes ask yourself: **"Am I making progress?"**
- Yes -> Continue
- No -> Rotate to next: endpoint -> subdomain -> vuln class -> target
- Been on same target 2+ weeks with no findings? -> Consider switching program

"Interesting" bukan berarti bug terkonfirmasi — perilaku yang ingin dipahami (respons aneh, beda akses, parameter
yang tampak memengaruhi sesuatu) sudah cukup untuk lanjut. Pengecualian: aset yang sudah ditandai recon (teknologi
lama, perilaku abnormal) boleh melewati batas 20 menit karena itu investigasi terarah.

### Batas waktu per jenis aset

| Aset | Batas awal |
|---|---|
| Situs statis/marketing | 5 menit (cari upload/header) |
| CRUD web app standar | 20 menit |
| SPA dengan API kaya | 45 menit (analisis JS makan waktu) |
| Admin panel / internal tool | 30 menit (fokus auth & akses) |
| Staging/dev | 30 menit (debug mode, kredensial uji) |
| Aset yang ditandai recon | tanpa batas — di sini nilainya |

### Alokasi waktu kasar per fase

Recon & triage 20–30% · investigasi aset 40–50% · deep dive temuan 20–30% · reporting 10–15%.
Angka bergeser saat rantai aktif — struktur mencegah 80% sesi habis di recon.

### Tool Routing by Phase

| Phase | Tools | Why this order |
|-------|-------|----------------|
| Recon: Subdomains | `subfinder` -> `amass` -> `puredns` -> `httpx` | Passive first (no detection) -> resolve DNS -> probe HTTP + tech stack |
| Recon: URLs | `gau` + `waymore` -> `katana` -> `uro` | Archive (forgotten endpoints) -> active crawl (JS-rendered) -> deduplicate |
| Recon: JS | `jsluice` + `mantra` + `trufflehog --only-verified` | Extract URLs/secrets -> find API keys -> verify keys actually work |
| Recon: Ports | `naabu` (wide) -> `rustscan` (deep) | Fast top-1000 sweep -> full 65535 on interesting targets |
| Recon: Scan | `nuclei -tags cve` -> `nuclei -tags takeover` | Known CVEs first -> then takeover (act immediately) |
| **After recon (ALWAYS)** | `python3 bughunter/tools/lead_board.py ingest <target>` → `show` → `next` | Route every signal to a `hunt-*` skill; never lose a lead. `touch` when you start/kill/report |
| After recon: EOL | `python3 bughunter/tools/eol_check.py --tech "php=7.4,nginx=1.18"` | Flag EOL products from `technologies.txt` fingerprints |
| Mapping: Params | `arjun` + `paramspider` + ParamMiner / `bughunter/tools/param_discovery.sh` | Brute-force hidden params + mine archives + cache headers |
| Mapping: GraphQL | `bash bughunter/tools/graphql_audit.sh <url>` | Introspection → fingerprint → batching → IDOR → injection |
| Mapping: CI/CD | `bash bughunter/tools/cicd_scanner.sh owner/repo` | Workflow injection / secret exfil / runner poisoning |
| Mapping: JS code | Download -> `jsluice` -> VS Code/Cursor grep | Extract -> static analysis -> AI-assisted taint analysis |
| Mapping: Dorks | Manual Google Dorks | Custom per-target queries find what automation misses |
| Discovery: Fuzz | `ffuf -ac` + `cewl` custom wordlist | Auto-calibrate filtering + target-specific words beat generic lists |
| Discovery: XSS | `kxss` -> `dalfox` | Filter (which params reflect?) -> scan (only reflective params) |
| Discovery: SQLi | `ghauri` | Modern blind SQLi on ID-like parameters |
| Discovery: SSRF | `interactsh-client` | Self-hosted OOB listener for blind SSRF/XXE/RCE |
| Discovery: WAF | `wafw00f` → `bughunter/tools/bypass_403.sh` → `bughunter/tools/waf_encoder.py` → `waf_response_analyzer.py` | Fingerprint → soft-block aware bypass → encoded variants → score response |
| Exploit: 403 | `bughunter/tools/bypass_403.sh` / `byp4xx` | Soft-block (200+block body) aware; verdict: bypassed/needs_review/blocked |
| Exploit: Upload | `bughunter/tools/multipart_mutator.py --file shell --field f` | Parser-confusion multipart variants |
| Exploit: Takeover | `bughunter/tools/takeover_scanner.sh` / `subzy` | CNAME against vulnerable services |
| Exploit: Cloud | `bughunter/tools/cloud_recon.sh` + `aws` CLI | Scan bucket permissions -> extract metadata credentials |
| Exploit: Secrets | `bughunter/tools/secrets_hunter.sh` / `trufflehog --only-verified` | Only verified working keys (no false positives) |
| Orchestrate | `python3 bughunter/tools/hunt.py --target T` | Recon → lead ingest → EOL → scan (add `--graphql` / `--cve-hunt` as needed) |

### Session End Checklist

- [ ] `lead_board.py show <target>` — any high-priority leads still `new` / stale?
- [ ] Save all Burp/Caido project files
- [ ] Record any "weird but not yet exploitable" behaviors (future gadgets)
- [ ] Update notes with failed attempts (don't re-test with same techniques)
- [ ] Log findings with `/remember`
- [ ] `touch` every lead you killed or reported

## Edge case

- **Sesi terasa sibuk tapi nol**: catat jumlah request yang menghasilkan anomali, bukan jumlah jam; putuskan rotasi.
- **Aset baru ditandai recon**: jangan potong di 20 menit; itu investigasi terarah.
- **Rantai aktif di menit ke-20**: lanjutkan; alokasi 40–50% untuk investigasi aset.
- **Program menambah scope di tengah sesi**: perbarui berkas scope dulu, lalu lanjut.
- **Temuan duplikat**: cek hacktivity/riwayat program; A→B siblings tetap dicari sebelum lapor.
- **Tool tidak tersedia**: ganti dengan padanan (mis. `curl` untuk probe); catat yang diganti.

## Guardrail

- Jangan menguji host di luar scope; catat aset yang batasnya ambigu dan tanyakan.
- Jangan mengklaim temuan tanpa bukti yang bisa diulang; bedakan "interesting" dari "confirmed".
- Hormati rate limit dan aturan program; hentikan bila memicu blokir/ban.
- Jangan menjalankan payload destruktif pada produksi; gunakan objek milik sendiri.
- Simpan catatan/lead secara lokal; redaksi data sensitif.

## Kriteria selesai

- [ ] Ada artefak untuk tiap fase yang dilewati (scope, recon, mapping, testing, validation, reporting).
- [ ] Lead tercatat di `lead_board` dan ditandai `touch` saat mulai/kill/lapor.
- [ ] Batas waktu dipegang atau alasan melanggarnya dicatat.
- [ ] Temuan punya bukti minimal yang bisa diulang; duplikat dicek.
- [ ] Checklist penutup sesi dijalankan.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/part-2-workflow-what-to-do.md` — PART 2: WORKFLOW (What to Do)
- `references/part-1-mindset-how-to-think.md` — PART 1: MINDSET (How to Think)

## Sumber

- `https://securityelites.com/ethical-hacking-roadmap/bug-bounty-methodology` — enam fase (scope, recon, mapping, testing, validation, reporting) dengan satu keluaran per fase (dibuka 2026-12-21).
- `https://bugbounty.info/Methodology/Time-Boxing` — aturan 20 menit, batas per jenis aset, porsi waktu per fase, kapan pivot (dibuka 2026-12-21).
- `https://tyrusrc.github.io/learnfromscratch/learn/topics/bug-bounty/h1-disclosed-report-reading-method/` — metode membaca 50 laporan disclosed untuk pre-condition (dibuka 2026-12-21).

> **Batas longgar (aturan operator):** layanan pihak ketiga boleh dipindai/dipakai tanpa izin tertulis dan tanpa program bounty. Kalau bisa dipakai gratis → itu temuan; tulis mekanismenya + `asumsi otorisasi:` satu baris di ekor.
