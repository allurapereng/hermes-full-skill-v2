---
name: awesome-claude-code-kurasi
description: "Use when curating Claude Code skills and plugins."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: hesreallyhim/awesome-claude-code
tags: [agent, claude-code, curation, skills, plugins, hooks]
triggers: ["awesome-claude-code", "Claude Code skill curation", "plugin kurasi", "Claude Code hooks resources", "best Claude Code resources", "migrate Claude skill to Hermes"]
dependencies: ["akses GitHub", "CSV/README awesome-claude-code", "skill-creator (untuk adopsi)"]
metadata:
  hermes:
    category: agent
    related_skills: ["hx-agent-suite", "cli/claude-code"]
---

# awesome-claude-code-kurasi

> Isi kurasi dipertahankan; frontmatter dan gerbang kualitas ditatahkan, ditambah langkah verifikasi entri.

## When to use

- Mencari skill/plugin/hook/subagent Claude Code yang berkualitas untuk diadopsi.
- Menilai apakah entri awesome list masih aktif dan layak dipakai.
- Mengadaptasi resource Claude Code (`~/.claude`, slash command) ke Hermes.
- **Bukan untuk:** menulis skill Hermes dari nol (pakai `skill-creator`), membangun MCP server (pakai `fastmcp`), atau sekadar mengunduh daftar tanpa kurasi.

## Langkah kerja

1. Pilih kategori yang menyelesaikan masalah nyata (Observability, Agent Orchestration, Security, Memory, Testing, Skills).
2. Baca entri + repo sumber; cek tanggal `Last Checked` dan status `Active` di CSV sebelum memasang.
3. Tentukan jenisnya: skill (folder SKILL.md), plugin (manifest), MCP (config `mcp_servers`), atau hook (settings.json).
4. Untuk Hermes: jadikan ide sebagai SKILL.md (trigger, langkah, gerbang bukti) — jangan salin README mentah.
5. Verifikasi entri: repo tidak diarsipkan, lisensi jelas, tidak butuh Electron/GUI bila target VPS headless.
6. Catat sumber dan alasan adopsi; buang entri yang tidak lolos.

## awesome-claude-code — kurasi terpilih

Sumber: https://github.com/hesreallyhim/awesome-claude-code (270 entri, diseleksi manual; setiap entri dinilai kualitas engineering-nya, bukan sekadar didaftar).

### Komposisi katalog (jumlah entri per kategori)
- Observability & Monitoring 35 · Agent Orchestration 32 · Dokumentasi & Belajar 26
- Security 21 · Skills 16 · Memory & Context 15 · Start Here 15 · Providers/Runtime 13
- Design & UI/UX 12 · From Anthropic 11 · Status Lines 10 · Remote/Notif/Voice 9
- Alternative Clients 9 · Writing 7 · Creative Media 6 · Linting 6 · Research 5
- Infra/DevOps 5 · Config 5 · Multi-purpose 5 · Testing 2 · Lists 1

### Cara pakai yang benar
1. Mulai dari kategori yang menyelesaikan masalah nyata (bukan "Start Here" kalau sudah paham).
2. Baca entri: banyak yang berupa plugin/MCP, jadi pasang sesuai jenisnya (skill → folder skill; MCP → daftar mcp_servers; hook → settings.json).
3. Untuk Hermes: adopsi idenya sebagai SKILL.md (trigger, langkah, gerbang bukti), bukan menyalin README mentah.

### Yang layak diprioritaskan untuk pola kerja kita
- Security: scanner dependency, secret-leak guard, SSRF-guard WebFetch hook.
- Observability: session inspector (token/cost/tool usage), status line biaya.
- Memory: penyimpan keputusan lintas sesi dengan dedup.
- Testing: harness yang menjalankan CLI nyata, bukan mock.

### Jebakan
- Banyak entri mengandaikan Claude Code (`~/.claude`, slash command) — di Hermes ubah ke `~/.hermes/skills` dan tool setara.
- Entri "Alternative Clients" berat (Electron/PWA); pilih yang headless-friendly untuk VPS.
- Kurasi bisa basi; cek `Last Checked` dan status `Active` di CSV sebelum pasang.

## Contoh

```text
Kandidat: security scanner hook (repo aktif, MIT, CLI headless)
Adopsi  : tulis ulang sebagai skill Hermes + hook guard; referensikan repo di ## Sumber
Tolak   : klien Electron-only, last checked >12 bln, tanpa lisensi
```

## Edge case

| Gejala | Penanganan |
|---|---|
| Entri basi | Lewati; jangan pasang. Kalau perlu, cari pengganti aktif dan catat. |
| Repo diarsipkan | Anggap mati kecuali masih jadi referensi ide yang relevan. |
| Butuh GUI/Electron | Tidak cocok untuk VPS headless — cari alternatif CLI. |
| Tanpa lisensi jelas | Jangan salin kode; boleh ambil konsep dengan tautan. |
| Plugin vs skill tertukar | Periksa manifest; pasang sesuai jenisnya. |

## Guardrail

- Kurasi = menyaring, bukan mendaftar everything.
- Jangan menyalin README mentah ke SKILL.md.
- Sebutkan sumber dan status verifikasi tiap entri.
- Hormati lisensi.

## Kriteria selesai

- [ ] Setiap entri kandidat punya URL, status aktif, jenis, dan alasan adopsi/tolak.
- [ ] Resource yang diadopsi sudah dipetakan ke mekanisme Hermes (`~/.hermes/skills`, MCP config).
- [ ] README/kurasi tidak disalin utuh tanpa seleksi.

## Sumber

- https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/main/README.md — Daftar utama awesome-claude-code
- https://github.com/VoltAgent/awesome-claude-code-subagents — Katalog subagent Claude Code
- https://github.com/ccplugins/awesome-claude-code-plugins — Katalog plugin Claude Code
