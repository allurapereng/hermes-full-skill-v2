---
name: openclaw-migration
description: "Use when migrasi setup OpenClaw ke Hermes."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [migrasi, openclaw, hermes, memories, skills, import]
triggers:
  - pindah dari OpenClaw/Clawdbot/Moldbot ke Hermes
  - impor SOUL, MEMORY, USER, skills dari ~/.openclaw
  - migrasi gagal: direktori atau kunci API tidak ditemukan
  - butuh dry-run sebelum menimpa konfigurasi Hermes
dependencies: [hermes-cli, agent-importers-plugin]
metadata:
  hermes:
    category: migration
    tags: [migrasi, openclaw, hermes]
    related_skills: [hermes-agent, openclaw-migration, hermes-core]
---

# OpenClaw → Hermes Migration

Memindahkan persona, memori, skills, dan pengaturan model dari OpenClaw ke Hermes dengan pratinjau
dan resolusi konflik per item. Sumber default `~/.openclaw/`; direktori legacy `~/.clawdbot/` dan
`~/.moltbot/` dideteksi otomatis.

## When to use

- Pengguna punya setup OpenClaw (atau Clawdbot/Moldbot) dan ingin pindah ke Hermes.
- Perlu memindahkan `SOUL.md`, `MEMORY.md`, `USER.md`, skills, MCP server, atau setelan provider.
- Ingin melihat pratinjau rencana migrasi sebelum ada perubahan di `~/.hermes/`.
- **Bukan untuk:** migrasi antar-profil Hermes (`hermes profile`); memindahkan sesi/riwayat percakapan
  (timer reset idle/harian tidak diimpor); mengimpor setup Claude Code/Codex/Cursor (plugin yang sama
  punya perintah `import-agent` untuk itu).

## Langkah kerja

1. **Pasang plugin sekali per profil**:
   ```bash
   hermes plugins install agent-importers
   ```
2. **Pratinjau** (tidak mengubah apa pun):
   ```bash
   hermes import-agent openclaw --dry-run
   ```
3. **Baca ringkasan**: apa yang bisa dipindah, apa yang diarsipkan, konflik apa yang muncul.
   Perintah ini selalu menampilkan pratinjau lalu meminta konfirmasi sebelum menerapkan.
4. **Pilih preset**: `user-data` (tanpa konfigurasi infra) atau `full`. **Tidak ada preset yang
   mengimpor rahasia** — kunci API hanya ikut bila `--migrate-secrets` disebut eksplisit.
5. **Tangani konflik** — `--overwrite` untuk menimpa berkas Hermes, atau
   `--skill-conflict skip|overwrite|rename` (`rename` membuat salinan `-imported`).
6. **Tentukan tujuan**: `--workspace-target <path>` untuk `AGENTS.md`.
7. **Jalankan**:
   ```bash
   hermes import-agent openclaw --preset full --migrate-secrets --yes
   ```
8. **Verifikasi pasca-migrasi**: `~/.hermes/SOUL.md`, `~/.hermes/memories/{MEMORY,USER}.md`,
   `~/.hermes/skills/openclaw-imports/`, `config.yaml` (model/provider), lalu sesi baru + `/skills`.
9. **Bersih-bersih** setelah yakin: `hermes claw cleanup` (ganti nama direktori OpenClaw lama ke
   `.pre-migration/` agar tidak ada dua sumber kebenaran).

## Contoh

```bash
# 1) pratinjau cepat
hermes import-agent openclaw --dry-run

# 2) migrasi data pengguna saja, tanpa rahasia
hermes import-agent openclaw --preset user-data --yes

# 3) lihat konflik skill dan pilih rename
hermes import-agent openclaw --skill-conflict rename

# 4) fallback bila plugin belum terpasang
hermes claw migrate --dry-run
```

## Edge case

- **"OpenClaw directory not found"**: cek `~/.openclaw/`, `~/.clawdbot/`, `~/.moltbot/`, atau pakai
  `--source /path/ke/openclaw`.
- **"No provider API keys found"**: kunci bisa ada di `openclaw.json` (`models.providers.*.apiKey`),
  `~/.openclaw/.env`, sub-objek `env`, atau `agents/main/agent/auth-profiles.json`; keempatnya dicek.
  SecretRef `source: "file"`/`"exec"` tidak bisa di-resolve otomatis → set lewat `hermes config set`.
- **Skills tidak muncul**: hasil masuk `~/.hermes/skills/openclaw-imports/`; mulai sesi baru atau `/skills`.
- **Workspace tidak ketemu**: OpenClaw baru memakai `workspace-main/` (dan `workspace-{agentId}` untuk
  multi-agen); `workspace/`, `workspace.default/`, `workspace-main/` diperiksa berurutan.
- **TTS tidak ikut**: setelan ada di `messages.tts.providers.*` dan `talk`; bila diset via UI OpenClaw,
  set manual: `hermes config set tts.elevenlabs.voice_id <ID>`.
- **Sudah pernah migrasi**: tidak ada perubahan untuk setup yang sudah berjalan.
- **Backup**: default menulis restore-point `~/.hermes/backups/pre-migration-*.zip`; `--no-backup` melewatinya.

## Guardrail

- Selalu `--dry-run` dulu; jangan menjalankan `--overwrite` tanpa membaca daftar konflik.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menghapus `~/.openclaw` sebelum verifikasi; `cleanup` hanya setelah semua berjalan.
- Jangan menganggap `hermes claw migrate` sebagai jalur utama — ia legacy yang sekarang diteruskan plugin.
- Jangan mengklaim "migrasi selesai" tanpa memeriksa berkas hasil di disk.

## Kriteria selesai

- `--dry-run` dijalankan dan ringkasannya dibaca sebelum apply.
- Berkas hasil ada di disk dan berisi (SOUL, memories, skills) — diperiksa, bukan diasumsikan.
- Kunci API masuk hanya bila diminta; rahasia tidak tampil di log/laporan.
- Konflik skill terselesaikan sesuai pilihan; laporan menyebut item yang diarsipkan/dilewati.

## Detail references

- `references/user-interaction-protocol.md` — cara bertanya/konfirmasi ke pengguna.
- `references/important-rules.md` — aturan yang tidak boleh dilanggar.
- `references/post-run-reporting-rules.md` — bentuk laporan setelah migrasi.
- `references/commands.md`, `references/decision-to-command-mapping.md`, `references/path-resolution.md`.

## Sumber

- `https://hermesagent.com/docs/guides/migrate-from-openclaw` — perintah `hermes import-agent openclaw`,
  opsi `--dry-run/--preset/--migrate-secrets/--overwrite/--skill-conflict/--no-backup`, tabel pemetaan,
  backup `pre-migration-*.zip`, `hermes claw cleanup`, catatan plugin `agent-importers` (dibuka 2026-12-21).
- `https://github.com/NousResearch/hermes-official-plugins/blob/main/agent-importers/skills/openclaw-migration/SKILL.md`
  — skill migrasi kini milik plugin (dibuka 2026-12-21).
