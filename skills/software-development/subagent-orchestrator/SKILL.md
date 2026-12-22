---
name: subagent-orchestrator
description: 'Use when splitting work across parallel subagents.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Subagent orchestrator

## When to use

- Satu tugas menyentuh 3+ berkas/komponen, atau perlu beberapa agen jalan bersamaan (planner + builder + tester + browser) dengan cakupan terpisah.
- Pernah kena batas kuota di tengah tugas dan perlu routing model hemat + isolasi konteks per agen.
- Tugas menggabungkan perencanaan dan implementasi, dan Anda ingin packet konteks eksplisit (file yang dibaca/ditulis/diabaikan) sebelum agen mana pun mulai.
- Bukan untuk: edit satu file, skrip <50 baris, atau sekadar bertanya/membuat rencana tanpa eksekusi (pakai `plan`).

## Alur kerja

**Sebelum ada agen jalan:**

1. **Phase 1 — DECOMPOSE.** Tulis MISSION BRIEF: goal satu kalimat, jumlah agen, strategi kuota, biaya token (LOW/MEDIUM/HIGH), tabel agen (ID, role, scope persis, model, input, output, depends on).
2. **Phase 2 — QUOTA ROUTING.**
   - Task >20 file atau >500 baris kode baru → Gemini Flash untuk semua; Sonnet hanya review akhir.
   - Task UI kreatif/logika kompleks/desain API → Sonnet untuk builder, Flash untuk sisanya.
   - Selain itu → Flash untuk semua. Cap: Sonnet maksimal 1 subagent per misi.
3. **Phase 3 — CONTEXT ISOLATION.** Satu AGENT CONTEXT PACKET per agen: "Files to read", "Files to write", "Do NOT read", dan potongan `GEMINI.md` yang relevan saja.

**Saat jalan:**

4. Spawn agen independen paralel; agen yang `Depends on` menunggu hasil agen lain.
5. Jaga tetap hidup: jangan diam lebih dari satu giliran agen; bila terblokir, sebut alasannya eksplisit.
6. Pantau kuota; pause bila mendekati batas sebelum menjalankan agen berikutnya.

**Setelah selesai:**

7. Kumpulkan artefak tiap agen, lalu **3-point spot check**: (a) apakah tetap dalam scope yang ditetapkan, (b) ada konflik import/export dengan keluaran agen lain, (c) ada placeholder "TODO"/"implement later".
8. Bila ada yang gagal → **jangan lanjut**, jangan jalankan ulang seluruh misi. Identifikasi titik gagal, spawn satu agen perbaikan dengan scope hanya file rusak + pesan error, lalu validasi perbaikan sebelum lanjut.
9. Snapshot akhir & integration check sebelum menyatakan selesai.

## Perintah kunci

```
MISSION BRIEF
─────────────────────────────────────────
Goal: [one sentence, what done looks like]
Total Agents: [N]
Quota Strategy: [FLASH / SONNET / MIXED]
Expected Token Cost: [LOW / MEDIUM / HIGH]

AGENTS:
[1] ID: agent-001
    Role: [Planner / Builder / Tester / Browser]
    Scope: [exact files or URLs this agent touches]
    Model: [Gemini Flash / Claude Sonnet]
    Input: [what it receives]
    Output: [what it produces]
    Depends on: [none / agent-001]
─────────────────────────────────────────
```

```
Is this task > 20 files OR > 500 lines of new code?
  YES → Use Gemini Flash for all agents. Reserve Sonnet for final review only.
  NO  → Is this task creative UI / complex logic / API design?
          YES → Use Sonnet for builder agent, Flash for all others.
          NO  → Use Gemini Flash for everything.
```

```
AGENT CONTEXT PACKET — agent-[ID]
Files to read: [list only what this agent needs]
Files to write: [list only what this agent will create/edit]
Do NOT read: [explicitly exclude irrelevant files]
Knowledge: [paste only the relevant section of GEMINI.md]
```

```bash
# pasang skill secara aditif (menolak menimpa target/ancestor symlink)
node scripts/install.js
# target: ~/.agents/skills/subagent-orchestrator ; tidak ada flag dry-run
```

## Jebakan

- **Claude Opus → jangan pernah** untuk subagent; terlalu mahal. (Routing hemat tetap harus menjaga validasi wajib.)
- **Browser subagent** tidak punya pool kuota terpisah — maksimal 1 per misi.
- **Jangan jalankan ulang seluruh misi** saat satu agen gagal; perbaiki hanya file rusak dengan satu agen.
- **Placeholder lolos** kalau spot check tidak membaca artefak; "TODO" berarti belum selesai meski file ada.
- **Scope kabur** membuat dua agen menulis file yang sama; tulis daftar file eksplisit dan "Do NOT read".
- **Installer menolak menimpa**: jika target sudah ada, ia exit 1 — jangan hapus paksa; review manual.
- **Konteks besar** memperlambat dan membakar token; kirim hanya potongan `GEMINI.md` yang relevan.
- Jangan mengklaim selesai hanya dari ringkasan agen; baca artefaknya.

## Verifikasi

- Tiap artefak agen ada dan ukurannya >0; spot check 3 poin lulus untuk semua agen.
- Jalankan pemeriksaan integrasi (build/test) setelah penggabungan, bukan hanya per agen.
- Uji satu kasus gagal (satu agen mengembalikan TODO) — alur perbaikan harus terpicu, bukan dinyatakan selesai.
- `node scripts/install.js` pada target yang sudah ada harus gagal dengan pesan jelas (exit 1).

## Sumber

- https://www.anthropic.com/engineering/building-effective-agents
- https://docs.claude.com/en/docs/claude-code/sub-agents
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
