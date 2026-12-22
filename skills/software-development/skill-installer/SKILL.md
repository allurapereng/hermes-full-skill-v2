---
name: skill-installer
description: "Use when installing or validating a SKILL.md."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [skill-installer, skills, packaging, validation, hermes]
triggers:
  - "install a skill from a folder"
  - "validate SKILL.md frontmatter"
  - "package or roll back installed skills"
dependencies: [python3]
metadata:
  hermes:
    category: software-development
---

# Skill installer

## When to use

- Memasang, memvalidasi, mendeteksi, memaket, atau me-rollback skill dari direktori lokal (`./incoming/my-skill`).
- Memeriksa apakah SKILL.md memenuhi spesifikasi Agent Skills sebelum disalin ke `~/.hermes/skills/` atau `~/.claude/skills/`.
- Menjalankan health check/status/library log atas skill yang sudah terpasang.

**Bukan untuk:** menulis isi skill baru (pakai `skill-creator`/`hermes-skill-creator`), memasang plugin marketplace Claude Code (`claude plugin`), atau mendaftarkan skill ke registry eksternal.

## Langkah kerja

1. Validasi dulu tanpa menulis apa pun:
   `python scripts/validate_skill.py ./incoming/my-skill` → JSON `{"valid": true|false, ...}`.
   Cek nama = nama direktori, huruf kecil/angka/tanda hubung, `description` tidak kosong, YAML ketat.
2. Pratinjau instalasi: `python scripts/install_skill.py --source ./incoming/my-skill --dry-run --json` (tidak membuat artefak).
3. Instal setelah lolos: `python scripts/install_skill.py --source ./incoming/my-skill --json`.
   Opsi: `--name <nama>` untuk override nama, `--force` untuk menimpa. Tanpa `--force`, tujuan yang sudah ada ditolak.
4. Deteksi kandidat tanpa memasang: `python scripts/detect_skills.py --path ./incoming`, lalu
   `python scripts/install_skill.py --detect --json` (tambahkan `--auto` hanya bila memang ingin memasang semua).
5. Rawat: `--status`, `--health` / `--health --repair`, `--log 20`, `--uninstall <nama>`, `--rollback <nama>`.
6. Paket dan verifikasi arsip: `python scripts/package_skill.py --source ./incoming/my-skill --output ./dist`,
   lalu `python scripts/package_skill.py --verify --output ./dist` (atau `--all`).

## Contoh

```bash
# 1) validasi (read-only) lalu pratinjau
python scripts/validate_skill.py ./incoming/my-skill
python scripts/install_skill.py --source ./incoming/my-skill --dry-run --json

# 2) pasang dan periksa status
python scripts/install_skill.py --source ./incoming/my-skill --json
python scripts/install_skill.py --status

# 3) rollback bila hasil tidak sesuai
python scripts/install_skill.py --rollback my-skill
```

## Edge case

- Penulisan multi-target, rotasi backup, repair, dan rollback bisa gagal sebagian. Simpan backup independen untuk state berharga dan baca laporan kegagalan sebelum mengulang.
- Perbandingan versi numerik bersifat perkiraan dan tidak menerapkan urutan prerelease SemVer penuh; jangan jadikan dasar upgrade/downgrade otomatis.
- Instalasi tidak mengeksekusi kode skill yang belum dikenal, dan tidak melakukan penemuan klien native, eksekusi, pemasangan akun remote, atau pembaruan registry eksternal.
- Jika `--source` berupa symlink atau direktori tujuan sudah ada, periksa dulu apakah itu memang skill yang dimaksud; jangan langsung `--force`.

## Guardrail

- Selalu `--dry-run` dulu; jangan memasang seluruh kandidat dengan `--auto` tanpa meninjau daftar.
- Jangan menimpa `SKILL.md.bak` lama atau backup milik skill lain.
- Klaim selesai hanya setelah keluaran JSON/exit code diperiksa, bukan setelah berkas disalin.

## Kriteria selesai

- `validate_skill.py` mengembalikan `valid: true` untuk sumber.
- `--dry-run` dan instalasi nyata memberi hasil yang bisa direproduksi (jalankan 2×, hasil sama).
- Status/health menunjukkan skill terdaftar; jalur rollback terbukti ada.

## Sumber

- https://claude.com/docs/skills/how-to — struktur folder skill, `SKILL.md` wajib, folder `scripts/`/`references/`/`assets/`.
- https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx — frontmatter: `name` 1–64 char cocok nama induk, `description` maks 1024, YAML ketat.
- https://github.com/GitGuardian/agent-skills/blob/main/docs/maintainers/distribution.md — validator `skills-ref`, `claude plugin validate .`, tes `npx skills add`.
- Skrip lokal: `scripts/validate_skill.py`, `install_skill.py`, `detect_skills.py`, `package_skill.py` (dijalankan `--help`; v3.0.0).
