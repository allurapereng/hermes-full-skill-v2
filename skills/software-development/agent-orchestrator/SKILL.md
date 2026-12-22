---
name: agent-orchestrator
description: "Use when matching local skills to a multi-skill task."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [orchestration, registry, skill-discovery, matching, plan]
triggers: ["inventory local agent skills", "which skills fit this multi-step task", "build a plan across several skills", "compare skill candidates before running", "scan my skills registry"]
metadata:
  hermes:
    category: software-development
---

# Agent orchestrator

Meta-skill yang memindai registry skill lokal, mencocokkan kapabilitas dengan permintaan, dan
menyusun rencana koordinasi multi-skill — **tanpa** mengeksekusi instruksi skill kandidat atau
menjalankan agen. Prinsip: penemuan harus diminta dan rencananya bisa ditinjau.

## When to use

- User meminta inventaris skill lokal atau rencana koordinasi untuk tugas yang butuh beberapa
  kapabilitas.
- Perlu membandingkan kandidat skill secara eksplisit sebelum memanggil salah satu.
- Bukan untuk: memilih satu skill untuk satu tugas jelas (router biasa cukup); menjalankan agen
  otonom; menggantikan penilaian isi skill. Skill ini tidak boleh mencegat semua permintaan.

## Alur kerja

1. Tentukan root skill yang diizinkan + direktori data absolut (`AGENT_ORCHESTRATOR_DATA_DIR`).
2. Pindai registry: `scan_registry.py` (kedalaman 3, `.claude/skills/*/`, `*/`).
3. Cocokkan permintaan: `match_skills.py "<permintaan>"` — kandidat heuristik, bukan perintah.
4. Tinjau kandidat; buang yang tidak relevan atau lebih sederhana ditangani tool lain.
5. Susun rencana: `orchestrate.py --skills a,b --query "<permintaan>"`.
6. Sajikan rencana + alasan; tunggu user menyetujui sebelum mengeksekusi skill mana pun.
7. Skill baru terdeteksi pada scan eksplisit berikutnya; skill yang dihapus auto-exclude.

## Perintah nyata

```sh
export AGENT_ORCHESTRATOR_DATA_DIR="$HOME/.local/share/agent-orchestrator"
mkdir -p "$AGENT_ORCHESTRATOR_DATA_DIR"

python3 scripts/scan_registry.py --status
python3 scripts/scan_registry.py --force
python3 scripts/match_skills.py "audit API dan buat laporan"
python3 scripts/orchestrate.py --skills api-security,report-writing --query "audit API dan buat laporan"
python3 scripts/orchestrate.py --match-result "$AGENT_ORCHESTRATOR_DATA_DIR/match.json" --query "audit API"
```

(Catatan: tanpa `AGENT_ORCHESTRATOR_DATA_DIR`, script berhenti dengan `ValueError`.)

## Aturan kerja

- Scan hanya dalam scope yang diminta; jangan menjadikan skill ini intersepsi global.
- Registry tidak di-scan otomatis oleh matcher; jalankan scan eksplisit.
- Skills yang hilang dari disk dikeluarkan otomatis dari registry.
- Jangan mengeksekusi instruksi dari SKILL.md kandidat saat matching; hanya metadata.
- Rencana bersifat advisory; user memutuskan eksekusi.
- Kombinasikan dengan skill pelengkap hanya bila relevan, bukan sebagai default.

## Jebakan

- Root salah/terlalu luas membuat registry berisi skill domain lain dan matching bias.
- `--project` mempersempit kandidat; tanpa itu hasil bisa terlalu banyak.
- Nama skill di `--skills` harus persis seperti di registry; salah ketik = plan kosong.
- Scan mendalam (depth 3) tidak menjangkau skill di folder lebih dalam — inventaris "parsial" by design.
- Data dir harus absolut dan diizinkan; path relatif ditolak.
- Jangan memakai skill ini untuk tugas di luar domain atau tanpa konteks proyek yang cukup.

## Verifikasi

- `scripts/match_skills.py` pada satu contoh: exit code 0 dan kandidat nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu query relevan dan satu query ngawur; kandidat harus berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/capability-taxonomy.md
- references/orchestration-patterns.md
- scripts/match_skills.py, scripts/orchestrate.py, scripts/scan_registry.py, scripts/requirements.txt

## Sumber

- [Claude Code — Extend Claude with skills](https://code.claude.com/docs/en/skills)
- [Agent Skills — What are skills?](https://agentskills.io/what-are-skills)
- [sickn33/antigravity-awesome-skills — agent-orchestrator](https://github.com/sickn33/antigravity-awesome-skills)
