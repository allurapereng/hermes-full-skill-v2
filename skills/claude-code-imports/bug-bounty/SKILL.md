---
name: bug-bounty
description: "Use when running a full bug bounty hunt end to end."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [bug-bounty, recon, hunting, report, hackerone]
triggers:
  - "butuh alur lengkap bug bounty dari recon sampai laporan"
  - "perlu template catatan sesi, lead, dan rabbit hole"
  - "ingin mengecek scope HackerOne atau aset cloud secara terprogram"
  - "ingin memakai metode what-changed atau CVE-seeded audit"
dependencies: [ffuf, nuclei, jq, curl]
metadata:
  hermes:
    category: claude-code-imports
    tags: [bug-bounty, recon, report]
    related_skills: [bb-methodology, web2-vuln-classes, web2-recon, security-arsenal]
---

# Bug Bounty Master Workflow

## When to use

Complete bug bounty workflow — recon, pre-hunt learning, hunting, validation, report.

Full pipeline: Recon -> Learn -> Hunt -> Validate -> Report. One skill for everything.

- Baru mulai dan butuh urutan end-to-end dengan perintah yang bisa ditempel.
- Butuh blok catatan sesi (leads, dead ends, anomalies, rabbit holes, confirmed bugs).
- Mau mengambil scope program HackerOne atau mengecek aset cloud secara terprogram.
- Ingin memakai "what changed" atau CVE-seeded audit terhadap codebase target.

**Bukan untuk:** aturan rotasi/berhenti dan pemilihan fase (pakai `bb-methodology`); satu kelas bug spesifik (pakai `web2-vuln-classes` atau skill kelasnya); laporan akhir ke platform (pakai `bug-bounty-submission`); target tanpa arah program (mulai dari penelusuran program).

## Langkah kerja

1. **Recon** — subdomain, URL, port, JS; catat di berkas sesi sebelum lanjut.
2. **Learn** — baca hacktivity/laporan disclosed untuk pre-condition, bukan payload.
3. **Hunt** — pilih kelas dari anomali; rotasi tiap 20 menit (lihat `bb-methodology`).
4. **Validate** — bukti minimal, bisa diulang, dengan baseline; pastikan bukan duplikat.
5. **Report** — ringkas, langkah reproduksi, dampak, satu saran perbaikan.
6. **Pre-hunt mental model** — tanya "kenapa developer membuat shortcut ini?" sebelum menembak payload.

## How Elite Hackers Think Differently

**Average hunter**: Runs tools, checks checklist, gives up after 30 min.
**Top 1%**: Builds a mental model of the app's internals. Asks "why does this work the way it does?" Not "what does this endpoint do?" but "what business decision led a developer to build it this way, and what shortcut might they have taken?"

## AI-Assisted Tools
- **strix** (usestrix.com) -- open-source AI scanner for automated initial sweep

## Cloud Asset Enumeration
```bash
# Manual S3 brute
for suffix in dev staging test backup api data assets static cdn; do
  code=$(curl -s -o /dev/null -w "%{http_code}" "https://${TARGET}-${suffix}.s3.amazonaws.com/")
  [ "$code" != "404" ] && echo "$code ${TARGET}-${suffix}.s3.amazonaws.com"
done
```

## API Endpoint Discovery
```bash
# ffuf API endpoint brute
ffuf -u https://TARGET/api/FUZZ -w /usr/share/seclists/Discovery/Web-Content/api/api-endpoints.txt -mc 200,201,301,302,403 -ac
```

## HackerOne Scope Retrieval
```bash
curl -s "https://hackerone.com/graphql" \
  -H "Content-Type: application/json" \
  -d '{"query":"query { team(handle: \"PROGRAM_HANDLE\") { name url structured_scopes_search { nodes { ... on StructuredScopeDocument { identifier eligible_for_bounty eligible_for_submission display_name instruction } } } } }"}' \
  | jq '.data.team.structured_scopes_search.nodes'
```

Bentuk query yang terverifikasi (h1domains, `hackerone.py`):

```graphql
query PolicySearchStructuredScopesQuery($handle: String!) {
  team(handle: $handle) {
    structured_scopes_search {
      nodes {
        ... on StructuredScopeDocument {
          identifier
          eligible_for_bounty
          eligible_for_submission
          display_name
          instruction
        }
      }
    }
  }
}
```

Versi lama memakai field `policy_scopes(archived: false) { edges { node { asset_type asset_identifier ... } } }`;
bila field itu tidak mengembalikan data, pakai `structured_scopes_search` (di atas) atau
`structured_scopes(archived: false, eligible_for_submission: true)`. Ambil himpunan domain dengan
`display_name == "Domain"` atau identifier berawalan `*`, lalu pecah per koma. Cek juga
`eligible_for_bounty` sebelum menjanjikan hadiah.

## Framework Quick Wins

**Laravel**: `/horizon`, `/telescope`, `/.env`, `/storage/logs/laravel.log`
**WordPress**: `/wp-json/wp/v2/users`, `/xmlrpc.php`, `/?author=1`
**Node.js**: `/.env`, `/graphql` (introspection), `/_debug`
**AWS Cognito**: `/oauth2/userInfo` (leaks Pool ID), CORS reflects arbitrary origins

## "What Changed" Method
1. Find disclosed report for similar tech
2. Get the fix commit
3. Read the diff -- identify the anti-pattern
4. Grep your target for that same anti-pattern

## Note-Taking System (Never Hunt Without This)
```markdown
# TARGET: company.com -- SESSION 1

## Interesting Leads (not confirmed bugs yet)
- [14:22] /api/v2/invoices/{id} -- no auth check visible in source, testing...

> **Before closing any 4xx/5xx:** grep the response body for the 8 framework trace patterns in web2-vuln-classes "Error Disclosure / Debug Endpoints". A 502 body containing a Node.js stack trace is not a dead end — it is a chain entry point.

## Dead Ends (don't revisit)
- /admin -> IP restricted, confirmed by trying 15+ bypass headers

## Anomalies
- GET /api/export returns 200 even when session cookie is missing
- Response time: POST /api/check-user -> 150ms (exists) vs 8ms (doesn't)

## Rabbit Holes (time-boxed, max 15 min each)
- [ ] 10 min: JWT kid injection on auth endpoint

## Confirmed Bugs
- [15:10] IDOR on /api/invoices/{id} -- read+write
```

## CVE-Seeded Audit Approach
1. **Build a CVE eval set** -- collect 5-10 prior CVEs for the target codebase
2. **Reproduce old bugs** -- verify you can find the pattern in older code
3. **Pattern-match forward** -- search for the same anti-pattern in current code
4. **Focus on wide attack surfaces** -- JS engines, parsers, anything processing untrusted external input

## Business Logic
- [ ] Negative quantities in cart
- [ ] Price parameter tampering
- [ ] Workflow skip (e.g., pay without checkout)
- [ ] Role escalation via registration fields
- [ ] Privilege persistence after downgrade

## Edge case

- **Scope bergerak**: program memperbarui daftar aset; ambil ulang scope dan catat tanggal pengambilan.
- **H1 GraphQL berubah**: `policy_scopes` bisa kosong/deprecated; fallback `structured_scopes_search`/`structured_scopes`.
- **Aset cloud di luar nama target**: bucket `target-dev` bisa milik pihak lain; konfirmasi kepemilikan sebelum lapor.
- **502/500 dengan stack trace**: jangan tutup sebagai dead end; grep pola trace dan jadikan pintu masuk rantai.
- **Endpoint tanpa auth check di source**: "terlihat di source" belum temuan; buktikan respons record pengguna lain.
- **Rabbit hole >15 menit**: hentikan, catat, lanjut; jangan kembali tanpa bukti baru.
- **Rate limit/ban**: turunkan tempo, catat; jangan menambah beban untuk mengejar satu endpoint.

## Guardrail

- Jangan menguji aset di luar scope; jangan menyentuh data pengguna nyata (pakai record/canary sendiri).
- Jangan mengklaim temuan dari "terlihat di source" atau perilaku tanpa respons nyata.
- Jangan menjalankan payload destruktif; bukti minimal dan bisa diulang.
- Redaksi token/PII; simpan catatan dan bukti lokal.
- Hentikan pengujian bila program meminta atau bila memicu blokir.

## Kriteria selesai

- [ ] Catatan sesi memuat leads, dead ends, anomalies, rabbit holes, confirmed bugs.
- [ ] Scope tersimpan dengan tanggal; host di luar scope tidak diuji.
- [ ] Setiap temuan punya bukti minimal yang bisa diulang dan cek duplikat.
- [ ] Laporan mengikuti format (ringkas, langkah, dampak, perbaikan).
- [ ] Lead yang mati/dilaporkan sudah ditandai.

## Lanjutan (references)

Bagian lanjutan dokumen ini ada di berkas terpisah (isi identik, dipisah agar SKILL.md <40 KB):
- `references/bagian-02.md`
- `references/bagian-03.md`

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan lanjutan

- `references/oauth-oidc.md`
- `references/ai-assisted-hunt-loop.md`
- `references/pre-hunt-mental-framework.md`
- `references/ffuf-advanced-techniques.md`
- `references/the-only-question-that-matters.md`
- `references/mindset-rules-from-top-hunters.md`
- `references/race-conditions.md`
- `references/rust-blockchain-source-code-hard-won-lessons.md`
- `references/file-upload.md`
- `references/standard-recon-pipeline.md`
- `references/static-analysis-semgrep-quick-audit.md`
- `references/tools-to-install-when-needed.md`
- `references/xss-cross-site-scripting.md`
- `references/subdomain-type-hunt-strategy.md`
- `references/quick-wins-checklist.md`
- `references/6-key-patterns-from-top-reports.md`
- `references/technology-fingerprinting.md`
- `references/detail-references.md`
- `references/go-binaries.md`
- `references/read-disclosed-reports.md`
- `references/threat-model-template.md`
- `references/the-top-1-mental-checklist.md`

## Sumber

- `https://github.com/zricethezav/h1domains/blob/master/hackerone.py` — query GraphQL `structured_scopes_search` + `structured_scopes` yang dipakai untuk mengambil scope HackerOne (dibuka 2026-12-21).
- `https://tyrusrc.github.io/learnfromscratch/learn/topics/bug-bounty/h1-disclosed-report-reading-method/` — metode membaca hacktivity untuk pre-condition (dibuka 2026-12-21).
- `https://securityelites.com/ethical-hacking-roadmap/bug-bounty-methodology` — fase loop dan keluaran per fase (dibuka 2026-12-21).
- `https://github.com/CyberKareem/kameHunt` — variant-analysis engine CVE-seeded dengan benchmark false positive (dibuka 2026-12-21).
