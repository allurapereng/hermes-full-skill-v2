---
name: credential-attack
description: "Use when spray kredensial terarah di bug bounty."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [password-spray, kredensial, bug-bounty, initial-access, ato]
triggers:
  - program mengizinkan uji kredensial dan ada login endpoint
  - butuh wordlist berbasis nama produk/tahun/kota target
  - spray menemukan kredensial valid dan harus di-chain
  - menentukan cara deteksi sukses spray (regex/oauth)
dependencies: [curl, python3]
metadata:
  hermes:
    category: claude-code-imports
    tags: [password-spray, kredensial, bug-bounty]
    related_skills: [bug-bounty, web2-recon, triage-validation, report-writing]
---

# CREDENTIAL ATTACK PIPELINE

Vektor initial-access nyata: kredensial lemah. Prinsipnya **satu kata sandi lemah dicoba ke banyak akun**
(bukan banyak kata sandi ke satu akun) untuk menghindari lockout, lalu di-throttle agar tidak memicu alarm.
Hit-rate naik dari 0,01% ke 1%+ bila daftar kata memakai kosakata target: `{Produk}{Tahun}!`,
`{Musim}{Tahun}`, `{Kota}123`, nama proyek internal.

## When to use

- Program terbuka secara tertulis untuk pengujian kredensial (baca `references/legal-guardrails.md`).
- Login endpoint/form sudah terpetakan dari recon, dan butuh uji apakah kebijakan kata sandi/lockout bisa ditembus.
- Ingin mengubah spray-hit menjadi temuan berdampak (ATO + IDOR/data di balik login).
- Butuh membedakan sukses/gagal secara andal (regex body, redirect, token OAuth).
- **Bukan untuk:** program yang melarang "brute force/password attacks" (berhenti, jangan tanya ulang);
  memakai corpus kata sandi bocor plaintext; menyerang banyak akun tanpa batas program.

## Langkah kerja

1. **Cek izin** (`references/when-to-run-credential-attack.md`): kata kunci izin + batas rate. Ragu → jangan.
2. **Susun wordlist kontekstual** dari OSINT target (nama produk, kota kantor, tahun, pola `Company+Year+!`).
   Pakai hash-prefix HIBP untuk validasi, **bukan** corpus plaintext.
3. **Tentukan panjang dan ritme**: satu kata sandi per siklus, jeda antar siklus, permintaan per akun per periode
   (mis. 4/jam) — meniru pola yang tidak memicu anomaly detection.
4. **Siapkan deteksi sukses**:
   - form: `--success-regex` atau `--fail-regex "Invalid|incorrect|wrong"` (wajib untuk produksi)
   - oauth: HTTP 200 + field `access_token` = sukses; 400 `invalid_grant`/401 = gagal
5. **Jalankan bertahap**, hentikan pada hit pertama (default) dan catat timestamp.
6. **Chain**: kredensial valid → masukkan sesi ke probing manual (`cookie`/`bearer`) → cari IDOR/business logic
   di balik login → lapor sebagai rantai "spray + IDOR mengekspos PII", bukan spray saja.
7. **Lapor dampak lockout** ke program bila ada akun terkunci, dengan timestamp dari audit log.

## Contoh

```bash
# form login: wajib fail regex bila tidak ada success regex
python3 tools/spray_orchestrator.sh --url https://app.example/login \
  --user-list users.txt --pass-list pass.txt \
  --fail-regex "Invalid|incorrect|wrong" --delay 3

# oauth: sukses = 200 dengan access_token
curl -s -X POST https://auth.example/token -d 'grant_type=password&username=u&password=P' \
  | jq -r '.access_token // "gagal"'
```

## Edge case

- **Tanpa regex**: heuristik redirect 3xx bisa salah pada situs yang selalu redirect → false positive.
- **Lockout**: kata sandi diputar lintas akun, satu akun satu percobaan per periode; hentikan bila ada
  indikasi kunci.
- **MFA/2FA**: spray sukses tapi login tetap ditolak = sesi tidak jadi; jangan melapor sebagai ATO.
- **SSO/O365/Okta**: parsing keluaran tool upstream kurang granular; verifikasi manual satu hit sebelum lanjut.
- **Session kedaluwarsa**: segera pakai setelah hit; token pendek umurnya.
- **Kata sandi valid tapi tak ada dampak** → mature BBP menolak "pilihan kata sandi buruk pengguna";
  cari dampak di balik login dulu.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan memakai data breach plaintext untuk login; HIBP hash-prefix boleh.
- Berhenti pada hit pertama kecuali membuktikan banyak akun berbagi kata sandi default (`--continue-on-hit`).
- Jangan melebihi batas rate program; catat setiap batch (jumlah percobaan, waktu, hasil).
- Jangan menyerang akun karyawan nyata di luar ruang lingkup; jangan mempublikasikan kredensial.

## Kriteria selesai

- Izin program dan batas rate tercatat (kutipan/tautan), sebelum eksekusi.
- Ada deteksi sukses yang eksplisit (regex/oauth), bukan heuristik mentah.
- Hit pertama diverifikasi manual; dampak di balik login dicoba sebagai rantai.
- Lockout (bila ada) dilaporkan dengan timestamp.
- Tidak ada kredensial yang tertulis di laporan tanpa redigasi.

## Detail references

- `references/when-to-run-credential-attack.md` — kapan boleh jalan.
- `references/legal-guardrails.md` — syarat izin, larangan corpus plaintext.
- `references/the-4-stage-pipeline.md` — pipeline 4 tahap.
- `references/operational-checklist.md`, `references/hard-guards-why-they-exist.md`.
- `references/common-pitfalls-learned-the-hard-way.md`, `references/tool-ladder-alternatives.md`.

## Sumber

- `https://attack.mitre.org/techniques/T1110/003/` — T1110.003 Password Spraying: satu/sedikit kata sandi
  ke banyak akun untuk menghindari lockout; throttling untuk menghindari alert; target SSH/SMB/LDAP/O365
  (dibuka 2026-12-21).
- `https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html` —
  definisi spraying vs stuffing, MFA disebut mencegah ~99,9% kompromi, defense in depth + metrik
  (dibuka 2026-12-21).
