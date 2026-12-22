---
name: claude-code-skills-katalog
description: "Use when picking vendor skills from VoltAgent."
vendor: VoltAgent/claude-code-skills
version: 1.2.0
author: kurasi-hermes
license: MIT
tags: [catalog, vendor-skills, claude-code, installation, curation]
triggers:
  - "find official vendor skill for Stripe or Supabase"
  - "install a skill from VoltAgent claude-code-skills"
  - "browse awasome agent skills catalog"
dependencies: [git, curl]
metadata:
  hermes:
    category: software-development
---

# Katalog skill vendor `claude-code-skills`

Sumber: https://github.com/VoltAgent/claude-code-skills — kumpulan skill buatan tim vendor dan komunitas (MIT, ±1.497 entri per README), hand-picked, kompatibel Claude Code, Codex, Cursor, Gemini CLI.

## When to use

- Butuh skill siap pakai untuk layanan pihak ketiga (Stripe, Supabase, Vercel, Cloudflare, Sentry, Resend, Shopify, Notion, Figma, GitHub Actions) dan ingin memilih entri yang resmi/dipelihara vendor.
- Ingin memasang **satu** skill dari repo katalog ke klien atau ke Hermes tanpa menarik seluruh repo.
- Ingin menilai kualitas entri katalog sebelum mengadopsinya (lisensi, kredensial contoh, contoh kode).

**Bukan untuk:** menulis skill dari nol (pakai `skill-creator`), memasang MCP server (pakai `mcp`/`mcporter`), atau memakai skill vendor tanpa memeriksa isinya.

## Langkah kerja

1. Tentukan kebutuhan dalam satu kata kunci layanan (`stripe`, `supabase`, `cloudflare`, `vercel`, `sentry`, `resend`, `shopify`).
2. Cari di README repo (`https://github.com/VoltAgent/claude-code-skills`) atau daftar kategori; catat path skill yang cocok.
3. Baca `SKILL.md` dan folder pendukungnya sebelum memasang. Periksa lisensi, rahasia contoh, dan perintah yang akan dijalankan.
4. Pasang hanya entri itu:
   - Claude Code: salin folder ke `~/.claude/skills/<nama>/SKILL.md` (atau gunakan `npx skills add <repo> --skill <nama>`).
   - Hermes: salin ke `~/.hermes/skills/<kategori>/<nama>/SKILL.md`.
5. Verifikasi router: deskripsi unik, tidak bentrok dengan skill yang sudah ada; jalankan pemeriksaan YAML/lint.
6. Catat sumber dan versi entri di catatan proyek agar bisa diperbarui.

## Contoh

```bash
# lihat katalog tanpa mengkloning seluruh isi
curl -sL https://raw.githubusercontent.com/VoltAgent/claude-code-skills/main/README.md | grep -i -E "stripe|supabase|cloudflare|vercel"

# pasang satu skill ke Hermes setelah meninjau isinya
mkdir -p ~/.hermes/skills/payments
cp -r ./claude-code-skills/skills/stripe ~/.hermes/skills/payments/stripe
```

## Kategori yang ada di katalog

- Payments: Stripe (checkout, billing, webhook, terminal, connect, tax)
- Data/Auth: Supabase, Neon, Turso, Clerk, Auth0
- Deploy/Edge: Vercel, Cloudflare (Workers, R2, KV, D1), Netlify, Fly.io
- Observability: Sentry, Datadog, Axiom, Grafana
- AI: OpenAI, Anthropic, Vercel AI SDK, LangChain
- Komunikasi: Resend, Twilio, Slack, Discord
- Lain-lain: Shopify, Airtable, Notion, Figma, GitHub Actions

## Aturan mutu saat mengadopsi

- Pertahankan `description` ≤ 60 karakter, akhiri titik, trigger dulu.
- Simpan hanya contoh kode yang benar-benar dijalankan; buang placeholder vendor.
- Skill vendor sering memuat kredensial contoh — ganti dengan env dan jangan commit rahasia.
- Jangan pasang 1000+ entri sekaligus: router menjadi berat dan benturan deskripsi meningkat.

## Edge case

- Nama folder skill harus sama dengan `name` di frontmatter; jika tidak, validator Agent Skills menolak.
- Repo bisa berubah cepat (tanpa rilis/tag); pin ke commit SHA saat mengutip path tertentu.
- Sebagian entri adalah skill komunitas, bukan resmi vendor — cek pemilik dan lisensi per folder.
- Jika `npx skills add` tidak tersedia di lingkungan, salin folder secara manual.

## Guardrail

- Jangan menjalankan skrip vendor tanpa membaca isinya terlebih dahulu.
- Jangan menyalin kredensial contoh ke berkas yang ter-commit.
- Jangan memasang entri yang deskripsinya bentrok dengan skill yang sudah terpasang.

## Kriteria selesai

- Satu entri terpasang dan lolos pemeriksaan YAML/lint.
- Sumber (URL + path skill) tercatat; lisensi dan kebutuhan env dicatat.
- Deskripsi entri tidak menimbulkan benturan routing.

## Sumber

- https://github.com/VoltAgent/claude-code-skills — README katalog (MIT, badge 1497+ skill, kategori).
- https://github.com/GitGuardian/agent-skills/blob/main/docs/maintainers/distribution.md — alur `npx skills add` dan validasi.
- https://claude.com/docs/skills/how-to — lokasi dan struktur `SKILL.md` yang sah.
