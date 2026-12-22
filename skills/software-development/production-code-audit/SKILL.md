---
name: production-code-audit
description: 'Use when auditing code for production readiness.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [code-review, production-readiness, owasp, asvs, audit]
triggers:
  - audit kode sebelum deploy produksi atau rilis besar
  - review keamanan berbasis diff (auth, trust boundary, dependency)
  - menilai kesiapan produksi dengan bukti dan celah yang tersisa
dependencies:
  - akses repo dan diff base...head
  - test suite, scanner (mis. semgrep), package audit
  - baseline OWASP Top 10 / ASVS (opsional)
metadata:
  hermes:
    category: software-development
    tags: [code-review, production-readiness, owasp, asvs, audit]
---

# production-code-audit — audit kesiapan produksi berbasis bukti

Scanner otomatis menemukan pola yang sudah dikenal; review manusia menemukan
flaw yang butuh konteks: cek otorisasi yang hilang, bypass business logic, dan
trust boundary yang salah tempat. Karena itu review aman sebaiknya berbasis
risiko, dilapisi tooling otomatis, bukan pembacaan dangkal seluruh baris.
Perubahan pipeline/CI juga direview sebagai kode produksi karena berjalan dengan
kredensial deploy.

## When to use

- Pengguna minta "make this production-ready", "audit my codebase", atau
  "optimize everything" sebelum rilis.
- Diff menyentuh autentikasi, sesi, otorisasi, kriptografi, parsing input,
  deserialisasi, upload file, atau perubahan trust boundary.
- Dependency, workflow CI, Dockerfile, atau manifest infra berubah.

**Bukan untuk:** menggantikan pentest dinamis, uji beban, atau review ahli
domain; sertifikasi keamanan formal; menilai kualitas gaya kode tanpa konteks
risiko. Jangan lanjut bila lingkup, izin, atau kriteria sukses tidak jelas.

## Langkah kerja

1. Tetapkan lingkup: repo, `base...head`, file yang dibaca penuh, dan file yang
   dikecualikan/tidak tersedia.
2. Baca diff dan kode sekitarnya; tandai pemicu review mendalam (auth, trust
   boundary, build/delivery, dependency, diff besar/generated).
3. Periksa checklist yang bisa dijawab dari diff: kredensial/sesi/token dibuat,
   disimpan, dan diinvalidasi dengan benar; otorisasi per objek/aksi; validasi
   input dan encoding output; upload/deserialisasi; secret tidak di-commit;
   logging tanpa PII.
4. Jalankan gerbang otomatis yang tersedia dan catat hasil nyata:

```bash
git diff --stat <base>...<head>
git diff <base>...<head>
semgrep --config auto
npm audit --omit=dev    # atau: pip-audit
```

5. Untuk tiap temuan, tulis: `path:line`, pemicu, perilaku teramati, dampak dan
   alasan severity, perbaikan minimal dan mengapa perilaku lama dipertahankan.
6. Jalankan validasi (tes/scanner) dan catat perintah, lingkungan, hasil — atau
   tulis eksplisit "tidak dijalankan" beserta alasannya.
7. Tutup dengan celah tersisa (runtime tak didukung, deployment belum direview,
   konfigurasi eksternal) dan status kesiapan berbatas, bukan sertifikasi umum.

## Contoh

Format laporan:

```
Scope: repo, base/head, files fully read, excluded/unavailable files.
Finding: path:line, trigger, observed behavior, impact and severity rationale.
Repair: minimal change and why it preserves the intended behavior.
Validation: command/environment/result, or explicitly not run with reason.
Remaining gaps: unsupported runtime, unreviewed deployment, external config.
Readiness: evidence available and specific unresolved criteria; no blanket certification.
```

## Edge case

- File tidak terbaca/di-exclude → sebutkan; jangan menyimpulkan aman.
- Generated code/diff raksasa → pisahkan review atau tambah reviewer.
- Tes lulus bukan bukti aman; cari test yang tidak menguji jalur otorisasi.
- Dependency baru → periksa provenance, maintainer, dan install script.
- Temuan hipotetis tanpa bukti → tandai sebagai dugaan, jangan sebagai confirmed.
- Lingkungan produksi berbeda dari lokal → nyatakan sebagai celah verifikasi.

## Guardrail

- Jangan memberi sertifikasi "aman secara menyeluruh"; sertakan kriteria yang
  belum terpenuhi.
- Jangan mengeksfiltrasi secret/PII ke laporan; redaksi.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menyamakan lolos scanner dengan tidak ada kerentanan.
- Berhenti dan tanya bila input, izin, atau definisi sukses hilang.

## Kriteria selesai

- Laporan memuat lingkup, temuan ber-bukti, perbaikan, validasi, dan celah.
- Setiap klaim punya path/baris atau hasil perintah yang bisa direproduksi.
- Status kesiapan eksplisit tentang apa yang belum diverifikasi.

## Sumber

- https://owasp.github.io/DevSecOpsGuideline/2-Process/2-2-Develop/2-2-3-Secure-Code-Review/ — pemicu review berbasis risiko
- https://nhimg.org/secure-code-review-checklist — checklist auth, authz, secret, input
- https://owasp.org/www-project-application-security-verification-standard/ — baseline ASVS
