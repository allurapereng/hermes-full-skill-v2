---
name: security-audit
description: "Use when auditing source and config for security defects."
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Security Audit (source review)

Review source code dan konfigurasi untuk cacat keamanan dengan disiplin bukti: setiap temuan
dibuktikan lewat kode pada revisi yang direview, diberi verdict, lalu diremediasi minimal.
Mulai dari revisi, file, dan pertanyaan keamanan yang masuk scope.

## When to Use

- Minta review keamanan source code / konfigurasi (authz, tenant isolation, secret handling, input validation).
- Butuh laporan temuan berformat (JSON) yang bisa divalidasi mesin, atau review satu operasi terlindungi.
- Ingin menguji apakah control di kode benar-benar menegakkan aturan (bukan sekadar ada di dokumen).
- Bukan untuk: penetration test black-box live (pakai skill pentest/security terkait); bukan untuk audit kontrak Solidity; bukan untuk compliance checklist tanpa membaca kode.

## Alur kerja

1. **Tetapkan scope.** Sebut revisi (commit/branch), file yang direview, dan pertanyaan keamanan.
   Pertanyaan sempit → jawab langsung. Review luas → identifikasi resource terlindungi,
   principal yang boleh mengakses, dan titik penegakan aturan. Cantumkan scope + gap di laporan.
2. **Nyatakan kontrol yang diharapkan** dalam bahasa aplikasi (mis. "tenant mana yang boleh update record").
   Telusuri jalur kode normal: caller → middleware → data access layer. Cek entry point alternatif
   yang menjalankan operasi terlindungi yang sama (route lain, job, GraphQL resolver, admin API).
3. **Cari bukti yang melawan dugaan.** Cek wrapper, konfigurasi, storage policy, dan test yang sudah ada
   yang mungkin sudah menegakkan aturan. Sitir path relatif repo + nomor baris dari revisi yang direview.
   Bukti: inspeksi source, test yang di-check-in, atau diagnostik ter-redaksi yang sudah ada.
4. **Beri verdict.**
   - `confirmed`: bukti menunjukkan kontrol hilang **dan** efeknya.
   - `needs_validation`: sebut fakta yang belum ada + artefak yang bisa diperiksa pemilik (mis. effective deployment manifest, config runtime).
   - `rejected`: ada kontrol atau jalur tak terjangkau yang membantah klaim.
5. **Temuan confirmed**: sebut resource terdampak, prasyarat, dampak, fix terkecil di titik yang memutuskan akses,
   dan perilaku test regresi yang diharapkan. Severity hanya untuk confirmed, dibatasi oleh dampak yang dibuktikan.
6. **Laporan.** Utamakan confirmed, urut dampak; pertanyaan terbuka & gap scope tetap terlihat.
   Tidak ada temuan → sebut komponen yang direview. Percakapan biasa → hasil inline.
7. **JSON report (bila diminta).** Ikuti `report-schema.json`: record terpisah untuk tiga verdict,
   fingerprint stabil per isu, array diurutkan berdasarkan fingerprint, `[]` bila kosong. Validasi:

```sh
node "<skill-directory>/validate-findings.cjs" "<report-directory>/findings.json"
node "<skill-directory>/validate-coverage-ledger.cjs" "<ledger-file>"   # bila ada Cloudflare coverage ledger
```

## Perintah nyata

```bash
# Kumpulkan konteks perubahan yang direview
git rev-parse HEAD
git diff --stat <base>..HEAD
git diff <base>..HEAD -- path/to/auth.ts | head -200

# Cari titik penegakan aturan (contoh)
rg -n "authorize|requireRole|tenant_id|where.*tenant|isAdmin" src/

# Validasi laporan JSON terhadap schema + aturan fingerprint
node validate-findings.cjs findings.json
```

Top-level adalah **array** (bukan objek `{findings:...}`). Field wajib per verdict (lihat
`report-schema.json`): confirmed → `verdict, fingerprint, title, description, root_cause,
intended_behavior, trace[], evidence[], conditions[], remediation, severity, confidence`;
needs_validation → `... trace, evidence, blockers, validation_plan` (tanpa severity);
rejected → `... trace, evidence, reason`. Bentuk minimal satu confirmed:

```json
[
  {
    "verdict": "confirmed",
    "fingerprint": "authz/tenant-update:src/api/records.ts:updateRecord",
    "title": "Cross-tenant record update",
    "description": "updateRecord loads by id without a tenant predicate",
    "root_cause": "WHERE clause omits tenant_id from session",
    "intended_behavior": "update only where record.tenant_id = session.tenant_id",
    "trace": [
      {"kind": "entrypoint", "file": "src/api/records.ts", "line": 120, "scope": "PATCH /records/:id", "description": "route handler"},
      {"kind": "sink", "file": "src/api/records.ts", "line": 142, "scope": "updateRecord", "description": "DB update by id"}
    ],
    "evidence": [
      {"file": "src/api/records.ts", "line": 142, "description": "query uses id only"}
    ],
    "conditions": [
      {"kind": "authorization_role", "description": "any authenticated tenant user"}
    ],
    "remediation": {"strategy": "add tenant_id predicate to the UPDATE ... WHERE"},
    "severity": {
      "likelihood": {"score": "medium", "reason": "id enumerable via list endpoint"},
      "impact": {"score": "high", "reason": "modifies another tenant's record"}
    },
    "confidence": {"score": "high", "reason": "control absent on all update paths"}
  }
]
```

## Jebakan

- **Mengarang nomor baris / path** → temuan langsung `rejected`; sitir hanya dari file yang benar-benar dibaca pada revisi itu.
- **Menyimpulkan dari nama fungsi** ("terlihat seperti ada authorize") tanpa membaca wrapper/middleware → cek implementasi.
- **Melewatkan entry point alternatif** → kontrol bisa lolos di route lain, job queue, WebSocket, atau CLI admin.
- **Severity sebelum confirmed** → jangan beri severity untuk `needs_validation`.
- **`needs_validation` tanpa artefak** → sebut manifest/config yang bisa diperiksa pemilik; jangan ambigu.
- **Fingerprint berubah-ubah** (memuat line number/timestamp) → sort tidak stabil; pakai path+fungsi+jenis cacat.
- **`[]` untuk laporan "tidak ada temuan"** tapi tidak menyebut komponen yang direview → laporan tak bisa diaudit.
- **Test infosec di harness**: validator `.cjs` membaca schema lokal; jangan mengedit schema agar temuan lolos.
- Jangan jalankan eksploit, payload destruktif, atau akses data nyata saat review kode statis.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- `validate-findings.cjs` exit 0 untuk laporan yang dikirim; cek file JSON benar-benar berubah.

## Sumber

- https://owasp.org/www-project-top-ten/
- https://owasp.org/www-project-application-security-verification-standard/
- https://cwe.mitre.org/data/definitions/284.html
- https://owasp.org/www-project-cheat-sheets/
