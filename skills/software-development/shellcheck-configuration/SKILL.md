---
name: shellcheck-configuration
description: "Configure ShellCheck gates, directives and CI rules."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [shellcheck, shell, lint, ci, static-analysis, bash]
triggers:
  - memasang gate ShellCheck di CI/pre-commit untuk skrip shell
  - menentukan .shellcheckrc, directive disable, atau target shell yang benar
  - menangani false positive SCxxxx tanpa mematikan analisis
dependencies:
  - shellcheck (versi terbaru dari paket distro/brew/rilis resmi)
  - shell target diketahui: bash/sh/dash/ksh
  - CI atau pre-commit hook (opsional)
metadata:
  hermes:
    category: software-development
    tags: [shellcheck, shell, lint, ci, static-analysis]
    related_skills: [ci-cd-and-automation, semgrep-rule-variant-creator]
---

# ShellCheck configuration — gate lint shell yang bisa dipertanggungjawabkan

ShellCheck menganalisis skrip sh/bash dan memberi saran spesifik shell. Skrip
`#!/bin/sh` tidak sama dengan `#!/bin/bash`; konfigurasi target shell yang salah
menghasilkan temuan palsu atau temuan yang terlewat.

## When to use

- Menyiapkan lint shell di CI/CD, pre-commit, atau editor untuk repo dengan banyak skrip.
- Skrip sudah ada dan perlu dianalisis, dipahami kode `SCxxxx`-nya, lalu diperbaiki.
- False positive perlu ditekan dengan directive yang terdokumentasi, bukan mematikan seluruh aturan.
- Menyusun standar kualitas shell (target shell, flag ketat, pengecualian beralasan).

**Bukan untuk:** menulis ulang logika skrip agar lolos lint tanpa memahami perilaku;
analisis bahasa selain shell; menggantikan review keamanan (pakai `security-review`
atau `code-audit`).

## Langkah kerja

1. Pasang dan catat versi: `shellcheck --version`. Versi lama bisa tidak punya aturan/flag terbaru.
2. Tentukan target shell tiap skrip dari shebang; bila perlu, set `shell=bash` di `.shellcheckrc` atau `--shell=`.
3. Jalankan baseline read-only: `shellcheck -x <files>` (atau `--format=json`) dan simpan keluarannya.
4. Perbaiki temuan dari yang berdampak benar (quoting, word splitting, globbing), bukan sekadar menekan.
5. Untuk false positive yang sah: directive paling sempit (`# shellcheck disable=SC2086` di baris terkait), dengan alasan singkat. Hindari `disable=all`.
6. Pindahkan pengecualian berulang ke `.shellcheckrc` proyek; dokumentasikan alasannya di komentar.
7. Pasang gate CI/pre-commit dengan exit code sebagai penentu; uji satu skrip benar dan satu pelanggaran.
8. Aktifkan pemeriksaan opsional secara selektif (`enable=avoid-nullary-conditions`, `require-variable-braces`), jangan sekaligus tanpa membersihkan temuan.

## Contoh

```bash
# Pasang (pilih satu)
brew install shellcheck
apt-get install shellcheck
shellcheck --version

# Baseline
shellcheck -x scripts/*.sh
shellcheck --shell=sh --external-sources --check-sourced script.sh
shellcheck --format=json scripts/*.sh > shellcheck.json

# CI gate: gagal bila ada temuan
shellcheck --severity=style -x scripts/*.sh
```

```ini
# .shellcheckrc (root proyek)
shell=bash
external-sources=true
# SC1091: source dinamis yang tidak bisa diikuti
disable=SC1091
```

```bash
# Suppress satu instance, bukan seluruh file
# shellcheck disable=SC2086  # word splitting disengaja untuk daftar argumen
printf '%s\n' $ARGS
```

## Edge case

- **Target shell salah**: skrip `#!/bin/sh` yang memakai `[[ ]]`/array akan dikeluhkan; perbaiki shebang atau kode, jangan matikan aturan.
- **`source` dinamis**: `SC1091` sering muncul; gunakan `source-path`/`external-sources` atau directive di baris `source`.
- **Skrip yang di-source**: `-x` mengikuti sumber; bila gagal, daftar `source-path=SCRIPTDIR` di `.shellcheckrc`.
- **Pengecualian file-wide**: `# shellcheck disable=SC...` di awal file mematikan untuk seluruh file — hindari bila mungkin.
- **Versi CI beda**: pin versi shellcheck di CI agar hasil deterministik.
- **Skrip dihasilkan mesin**: boleh dikecualikan dari gate, tapi tandai jelas dan jangan campur dengan kode tangan.
- **Banyak temuan serentak**: perbaiki per kategori (SC2086, SC2046, SC2181) agar tidak ada regresi.

## Guardrail

- Jangan memakai `disable=all` atau menghapus gate untuk membuat CI hijau.
- Jangan mengubah perilaku skrip hanya agar lolos lint; verifikasi dengan test/perintah nyata.
- Setiap pengecualian harus sempit dan beralasan; catat SCxxxx-nya.
- Jangan mengklaim skrip "bersih" tanpa keluaran `shellcheck` yang benar-benar dijalankan.

## Kriteria selesai

- `shellcheck` dijalankan pada file target dengan exit 0, atau daftar temuan tersisa beserta alasan pengecualian.
- Konfigurasi target shell/flag tercermin di `.shellcheckrc` atau argumen CI.
- Gate gagal pada contoh pelanggaran dan lulus pada contoh benar (diuji).

## Sumber

- https://github.com/koalaman/shellcheck/wiki/directive
- https://github.com/koalaman/shellcheck/blob/master/shellcheck.1.md
- https://github.com/koalaman/shellcheck/wiki/Ignore
