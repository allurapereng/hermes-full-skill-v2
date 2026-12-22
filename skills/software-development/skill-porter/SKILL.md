---
name: skill-porter
description: 'Use when porting a Claude Code skill to Antigravity.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [claude-code, antigravity, skills, porting, migration]
triggers:
  - memindahkan skill Claude Code/Cursor ke Google Antigravity
  - ingin pratinjau diff penggantian nama tool sebelum dipasang
  - memasang bundle skill ke .agents/skills di workspace
dependencies:
  - python3 >= 3.9 (standard library saja)
  - pohon skill lokal yang sudah ditinjau (SKILL.md atau skills/<id>/SKILL.md)
  - git (opsional, untuk pin revisi)
metadata:
  hermes:
    category: software-development
    tags: [claude-code, antigravity, skills, porting, migration]
---

# Skill porter — adaptasi bundle skill ke Antigravity

Skill ini membungkus `scripts/port_skill.py`: menyalin bundle skill lokal
(`SKILL.md` + file pendukung) ke tujuan baru sambil mengganti **hanya**
identifier tool yang ditulis persis dalam backtick (`View`, `Edit`, `Bash`,
dan sejenisnya). Frontmatter dan byte file pendukung tidak diubah. Alat ini
tidak mengunduh, tidak menjalankan kode, tidak memasang global, dan tidak
menimpa tujuan yang sudah ada.

Catatan penting: Antigravity kini punya impor bawaan (`/migrate-agent-settings`
atau "Bring over my setup") yang memindahkan `~/.claude/skills/*/SKILL.md`
ke `skills/<skill>/SKILL.md`. Porter tetap berguna untuk pratinjau diff,
porting batch, pengecekan lisensi, dan tujuan workspace `.agents/skills/`.

## When to use

- Ingin memindahkan skill Claude Code/Cursor/Codex ke Google Antigravity
  atau klien lain dengan tool bernama berbeda.
- Perlu pratinjau (dry-run) sebelum menyalin, untuk melihat penggantian nama
  tool dan memastikan file pendukung ikut terbawa.
- Mau memasang skill ke `.agents/skills/<id>` di workspace proyek.
- Melakukan audit asal-usul (revisi, lisensi, kelengkapan) sebelum aktivasi.

**Bukan untuk:** mengonversi AST atau memigrasikan skrip yang memanggil API
klien secara programatis; mengambil skill dari URL (porter menolak URL —
unduh dan tinjau checkout lokal dulu); mengklaim kompatibilitas tanpa uji
pada klien tujuan; memakai jalur impor bawaan Antigravity untuk migrasi
penuh (gunakan `/migrate-agent-settings` bila itu yang diinginkan).

## Langkah kerja

1. Siapkan sumber lokal yang tenang (tidak sedang diubah proses lain) dan
   sudah ditinjau. Untuk repo multi-skill, root repo boleh dipakai asal
   berisi `skills/<lowercase-hyphenated-id>/SKILL.md`.

2. Pratinjau tanpa menulis:

```bash
python3 scripts/port_skill.py --source "/absolute/path/my-skill" --dry-run
```

   Sumber tunggal tanpa `--dest`/`--workspace` juga default ke pratinjau.
   Periksa diff: hanya identifier tool dalam backtick yang berubah; frontmatter
   dan file pendukung harus identik.

3. Salin ke staging baru (tujuan tidak boleh sudah ada):

```bash
python3 scripts/port_skill.py --source "/absolute/path/my-skill" \
  --dest "/absolute/path/staging"
```

4. Untuk pemasangan workspace (hanya menulis `.agents/skills/<id>` di cwd):

```bash
python3 scripts/port_skill.py --source "/absolute/path/my-skill" --workspace --dry-run
python3 scripts/port_skill.py --source "/absolute/path/my-skill" --workspace
```

   Pastikan host tujuan memang membaca `.agents/skills/`; Antigravity sendiri
   memakai `skills/<skill>/SKILL.md` di dalam plugin/workspace.

5. Tinjau manual hal yang tidak bisa diubah otomatis: referensi file konteks
   (`AGENTS.md`, `CLAUDE.md`), bentuk argumen tool, konfigurasi klien,
   dependensi, lisensi, dan urutan multi-agen. Lalu validasi dengan 11 tes
   bawaan:

```bash
python3 scripts/test_port_skill.py   # 11 tes, harus OK
```

6. Uji pemanggilan nyata di klien tujuan sebelum menyatakan kompatibel.

## Contoh

Repo multi-skill:

```bash
python3 scripts/port_skill.py --source "/abs/reviewed-repo" --dry-run
python3 scripts/port_skill.py --source "/abs/reviewed-repo" --dest "/abs/fresh-output"
```

Alat menolak: URL remote, symlink/file non-reguler, input > 1.000 file,
tujuan yang sudah ada, dan menulis ke luar `--dest`/`.agents/skills`.

## Edge case

- Jika server/klien memakai nama tool yang berbeda konteks (mis. `Bash` di
  Claude vs terminal di klien lain), penggantian tekstual bisa salah arti —
  verifikasi semantik argumen satu per satu.
- File pendukung dan skrip tidak diterjemahkan; bisa jadi masih memanggil
  tool/klien lama.
- Kegagalan disk bisa meninggalkan tujuan parsial; periksa dan hapus sebelum
  mengulang (porter tidak menimpa).
- Batas 1.000 file dan penolakan symlink membuat bundle besar perlu dipecah.
- Revisi upstream tanpa pin (`HEAD` bergeser) membuat hasil tidak reproducible;
  catat commit hash dan lisensi.
- Migrasi bawaan Antigravity menyalin ke lokasi plugin yang berbeda dari
  `.agents/skills`; jangan mencampur keduanya dalam satu proyek tanpa alasan.

## Guardrail

- Hanya jalankan pada pohon lokal milik Anda yang tidak sedang dimodifikasi.
- Jangan menjalankan skrip dari bundle tak tepercaya untuk "melihat isinya";
  baca dulu, baru jalankan bila perlu.
- Jangan memasang global atau menyalin ke lokasi sistem tanpa diminta.
- Jangan menimpa tujuan lama; arsipkan dan catat perubahan.
- Jangan mengklaim port berhasil hanya karena dry-run bersih.

## Kriteria selesai

- `--dry-run` menunjukkan diff yang hanya berisi penggantian tool yang benar.
- Tujuan baru berisi `SKILL.md` + semua file pendukung; `test_port_skill.py`
  lulus 11/11.
- Asal, revisi, lisensi, dan lokasi pemasangan tercatat.
- Uji pemanggilan di klien tujuan berhasil (atau keterbatasannya dilaporkan).

## Sumber

- https://docs.anthropic.com/en/docs/claude-code/skills — format SKILL.md, lokasi personal/project/plugin
- https://antigravity.google/docs/migration/claude-code — impor bawaan `/migrate-agent-settings`, `skills/<skill>/SKILL.md`
- `scripts/port_skill.py --help` dan `scripts/test_port_skill.py` — flag dan 11 tes (dijalankan lokal)
