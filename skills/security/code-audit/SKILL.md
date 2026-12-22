---
name: code-audit
description: "Use when reviewing source code for security flaws."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, code-review, sast, semgrep, codeql, owasp]
triggers:
  - "audit kode sumber keamanan"
  - "review keamanan pull request"
  - "jalankan semgrep / codeql"
dependencies: [semgrep, codeql, gitleaks, git]
metadata:
  hermes:
    category: security
    tags: [code-review, sast, threat-modeling]
    related_skills: [supply-chain-security, api-security, llm-security]
---

# Source Code Security Audit

Review keamanan kode yang berizin: mulai dari model ancaman dan entry point, jalankan SAST untuk
menandai kandidat, lalu **verifikasi manual** setiap kandidat dengan data flow. Output: temuan
yang bisa direproduksi, bukan dump scanner.

## When to use

- Ada repo/akses kode (white-box) untuk aplikasi, library, atau layanan dalam scope.
- Perlu review keamanan PR/diff sebelum merge (delta review) atau baseline review aplikasi baru.
- Ada hasil SAST yang perlu ditriase: mana yang benar, mana yang salah, dan apa dampaknya.
- Bukan untuk: audit biner tanpa sumber (pakai `hx-m-reverse-suite`); audit dependensi/pipeline saja
  (pakai `supply-chain-security`); review kualitas fungsional biasa tanpa sudut keamanan.

## Pagar & batas

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menjalankan exploit terhadap produksi; PoC hanya di lingkungan lokal/uji.
- Temuan harus menyebut file:line, jalur data, dan prasyarat. Jangan melaporkan "mungkin" tanpa bukti.
- Rahasia yang ditemukan: catat hash/prefix, jangan salin nilai penuh ke laporan.

## Langkah kerja

1. **Tentukan mode.** Baseline (seluruh repo) atau delta (diff/PR). Untuk delta: `git diff --stat base..head`,
   `git log --oneline base..head`, lalu fokus ke file yang berubah.
2. **Model ancaman singkat.** Daftar entry point (HTTP handler, queue consumer, CLI, file upload),
   trust boundary, dan aset berharga (auth, session, uang, PII, kunci). Tulis 5-10 baris, bukan dokumen tebal.
3. **Pindai otomatis.**
   - `semgrep scan --config auto --severity ERROR --severity WARNING .` (atau `--config p/owasp-top-ten`).
   - CodeQL: pakai query suite `default`, `security-extended`, atau `security-and-quality`.
   - Rahasia: `gitleaks detect --no-git -v` (atau `gitleaks git`).
   - Bahasa: Bandit (Python), gosec (Go), SpotBugs+FindSecBugs (Java).
4. **Triase tiap kandidat.** Tandai: reachable dari input? ada sanitasi/otorisasi? lingkungan butuh
   auth? Baca call path lengkap, jangan percaya pesan rule. Buang false positive dengan alasan tertulis.
5. **Periksa kelas manual yang sering lolos SAST.** IDOR/otorisasi per objek, multi-tenant isolation,
   logika bisnis (harga, kuota, race), SSRF, deserialisasi, path traversal, crypto (ECB, IV tetap,
   RNG lemah), dan manajemen sesi.
6. **Reproduksi.** Buat PoC lokal (unit test/reqwest/curl) atau bukti alur kode; untuk temuan tanpa
   PoC, tandai jelas sebagai "belum diverifikasi".
7. **Tulis finding**: judul, lokasi (file:line), data flow, dampak, prasyarat, PoC/verifikasi,
   perbaikan konkret, referensi CWE/ASVS bila relevan.
8. **Ringkas**: jumlah temuan per severity, cakupan yang diperiksa, dan yang belum (mis. kode generated,
   layanan eksternal).

## Contoh

```bash
# semgrep cepat + hanya temuan high-signal
semgrep scan --config auto --exclude vendor --exclude node_modules . | tail -40

# rule ephemeral untuk pattern spesifik (contoh: eval pada Python)
semgrep scan -e 'eval($X)' --lang python .

# CodeQL: analisis lalu jalankan suite keamanan
codeql database create /tmp/codeql-db --language=javascript --source-root .
codeql database analyze /tmp/codeql-db codeql/javascript-queries:codeql-suites/javascript-security-extended.qls \
  --format=sarif-latest --output=/tmp/results.sarif

# rahasia
gitleaks detect --no-git -v --redact
```

```python
# contoh pola yang dicari manual: otorisasi per objek hilang
@app.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int):
    return db.invoice(invoice_id)      # <- tidak ada cek pemilik/tenant
```

## Edge case

- **Generated / vendor code:** kecualikan, tapi catat; jangan laporkan temuan di library pihak ketiga
  seolah milik aplikasi.
- **Diff kecil tapi dampak besar:** perubahan middleware auth atau dependency bisa lebih penting dari
  diff fungsional; periksa file konfigurasi dan lockfile.
- **False positive `semgrep --config auto`:** rule generik sering salah; verifikasi dengan membaca.
- **Monorepo:** batasi ke paket yang berubah; CodeQL butuh database per bahasa.
- **Tidak ada build/test:** jangan mengklaim temuan runtime; tandai sebagai static-only.
- **Rahasia di git history:** `gitleaks git` bisa menemukan commit lama; rotasi kunci tetap wajib,
  menghapus dari history saja tidak cukup.

## Kriteria selesai

- [ ] Cakupan (repo, commit, path) dan mode (baseline/delta) tercatat.
- [ ] Semua kandidat SAST ditriase; false positive punya alasan.
- [ ] Temuan valid punya file:line, data flow, dampak, dan perbaikan.
- [ ] PoC atau langkah reproduksi ada untuk temuan high/critical.
- [ ] Tidak ada rahasia penuh di laporan; kode klien tidak dikirim ke layanan publik tanpa izin.

## Sumber

- OWASP Secure Code Review Cheat Sheet:
  https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html (dibuka 2026-12-21) —
  baseline vs delta review, batas manual review vs SAST.
- Semgrep — Run rules: https://docs.semgrep.dev/running-rules (dibuka 2026-12-21) — `semgrep scan`,
  rule ephemeral `-e`, rule YAML.
- GitHub — CodeQL query suites:
  https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-query-suites
  (dibuka 2026-12-21) — `default`, `security-extended`, `security-and-quality`.
- Checklist internal: `references/sast-review-checklist.md`.
