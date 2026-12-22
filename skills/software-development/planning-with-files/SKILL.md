---
name: planning-with-files
description: "Use when a multi-step task needs on-disk planning files."
vendor: ok-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Planning with Files

Work like Manus: Use persistent markdown files as your "working memory on disk."

## Important: Where Files Go

- **Templates** are in `templates/`
- **Your planning files** go in **your project directory**

| Location | What Goes There |
|----------|-----------------|
| Skill directory (`planning-with-files/`) | Templates, scripts, reference docs |
| Selected task directory in your project | `task_plan.md`, `findings.md`, `progress.md` |

## The Core Pattern

```
Context Window = RAM (volatile, limited)
Filesystem = Disk (persistent, unlimited)

→ Anything important gets written to disk.
```

## File Purposes

| File | Purpose | When to Update |
|------|---------|----------------|
| `task_plan.md` | Phases, progress, decisions | After each phase |
| `findings.md` | Research, discoveries | After ANY discovery |
| `progress.md` | Session log, test results | Throughout session |

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| FileNotFoundError | 1 | Created default config |
| API timeout | 2 | Added retry logic |
```

### 6. Never Repeat Failures
```
if action_failed:
    next_action != same_action
```
Track what you tried. Mutate the approach.

## The 3-Strike Error Protocol

```
ATTEMPT 1: Diagnose & Fix
  → Read error carefully
  → Identify root cause
  → Apply targeted fix

ATTEMPT 2: Alternative Approach
  → Same error? Try different method
  → Different tool? Different library?
  → NEVER repeat exact same failing action

ATTEMPT 3: Broader Rethink
  → Question assumptions
  → Search for solutions
  → Consider updating the plan

AFTER 3 FAILURES: Escalate to User
  → Explain what you tried
  → Share the specific error
  → Ask for guidance
```

## Read vs Write Decision Matrix

| Situation | Action | Reason |
|-----------|--------|--------|
| Just wrote a file | DON'T read | Content still in context |
| Viewed image/PDF | Write findings NOW | Multimodal → text before lost |
| Browser returned data | Write to file | Screenshots don't persist |
| Starting new phase | Read plan/findings | Re-orient if context stale |
| Error occurred | Read relevant file | Need current state to fix |
| Resuming after gap | Read all planning files | Recover state |

## The 5-Question Reboot Test

If you can answer these, your context management is solid:

| Question | Answer Source |
|----------|---------------|
| Where am I? | Current phase in task_plan.md |
| Where am I going? | Remaining phases |
| What's the goal? | Goal statement in plan |
| What have I learned? | findings.md |
| What have I done? | progress.md |

## Pemicu (When to Use)

- Tugas 3+ langkah, riset, atau proyek yang melewati banyak tool call dan tidak muat di konteks.
- Sesi panjang atau bisa terputus: perlu `task_plan.md` / `findings.md` / `progress.md` di disk agar bisa dilanjutkan.
- Butuh jejak keputusan, temuan, dan error yang bisa dibaca ulang (5-question reboot test).

**Bukan untuk:** pertanyaan singkat, edit satu berkas, atau pencarian cepat; menyimpan rencana hanya di todo/konteks tanpa berkas.

## Alur kerja

1. Buat plan di direktori proyek (bukan direktori skill): `bash scripts/init-session.sh "Nama Task"` -> `.planning/<tanggal>-<slug>/`.
2. Catat `PLAN_ID` (env) atau baca `.planning/.active_plan` untuk sesi paralel.
3. Tulis tujuan + fase di `task_plan.md`; update status fase hanya lewat `phase-status.sh <n> <status>` (aman untuk konkuren).
4. Tulis temuan ke `findings.md` segera setelah ditemukan; catat error + percobaan di `progress.md` (protokol 3-strike).
5. Sebelum keputusan penting, baca ulang plan + findings (jangan andalkan ingatan).
6. Akhiri dengan `check-complete.sh`; kalau gagal, kembali ke fase yang belum selesai, jangan mengklaim selesai.

## Perintah nyata

```bash
bash scripts/init-session.sh "Backend Refactor"
cat .planning/.active_plan
export PLAN_ID=2026-12-21-backend-refactor
sh scripts/phase-status.sh 1 in_progress
sh scripts/phase-status.sh 1 complete
sh scripts/plan-doctor.sh
bash scripts/check-complete.sh
bash scripts/attest-plan.sh
sh scripts/ledger-summary.sh
python3 scripts/session-catchup.py
```

## Jebakan

- Menaruh `task_plan.md` di direktori skill -> bukan di proyek; template tetap di skill, berkas kerja di proyek.
- Mengedit `task_plan.md` langsung untuk status fase -> tulis konkuren bisa sobek; pakai `phase-status.sh`.
- Mengulang aksi gagal yang sama -> catat attempt dan ubah pendekatan (3-strike: diagnosa, alternatif, rethink, lalu eskalasi).
- Mengandalkan ingatan setelah konteks panjang -> baca ulang plan/findings sebelum keputusan.
- Sesi paralel tanpa `PLAN_ID` -> `resolve-plan-dir.sh` memilih plan terbaru by mtime dan bisa salah plan.
- Menganggap `check-complete.sh` lulus padahal ada fase in_progress -> skrip melaporkan sisa fase; perbaiki dulu.

## Templates

Copy these templates to start:

- [templates/task_plan.md](templates/task_plan.md) — Phase tracking
- [templates/findings.md](templates/findings.md) — Research storage
- [templates/progress.md](templates/progress.md) — Session logging

## Advanced Topics

- **Manus Principles:** See [references/reference.md](references/reference.md)
- **Real Examples:** See [references/examples.md](references/examples.md)

## Anti-Patterns

| Don't | Do Instead |
|-------|------------|
| Use TodoWrite for persistence | Create task_plan.md file |
| State goals once and forget | Re-read plan before decisions |
| Hide errors and retry silently | Log errors to plan file |
| Stuff everything in context | Store large content in files |
| Start executing immediately | Create plan file FIRST |
| Repeat failed actions | Track attempts, mutate approach |
| Create files in skill directory | Create files in your project |

## Verifikasi

- Jalankan `scripts/attest-plan.ps1` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/scripts.md` — Scripts

## Rujukan lanjutan

- `references/new-plan-creation-contract.md`
- `references/first-restore-project-state.md`
- `references/critical-rules.md`
- `references/quick-start.md`

## Sumber

- https://github.com/OthmanAdi/planning-with-files — sumber template, skrip, dan kontrak plan
- https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills — pola skill + berkas pendamping
