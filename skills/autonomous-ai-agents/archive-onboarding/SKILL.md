---
name: archive-onboarding
description: "Use when unpacking an uploaded ZIP into a working setup."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [autonomous-ai-agents, archive, zip, onboarding, deployment, zip-slip]
triggers: ["user uploaded zip", "extract and deploy archive", "agent framework package", "SUPERAGENT zip", "unzip and run", "zip slip check"]
dependencies: ["unzip", "git", "python3 (opsional)", "sandbox/scratch dir"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["hx-agent-suite", "github/codebase-inspection"]
---

# archive-onboarding

> Isi dan referensi dipertahankan; ditambah penanganan zip-slip eksplisit (symlink/absolute path) dan urutan bukti.

## When to use

- Pengguna mengirim `.zip`/arsip berisi codebase, kerangka agen, atau tooling.
- Pengguna merujuk berkas yang diunggah dan mengharapkan tindakan langsung (ekstrak lalu jalankan).
- Nama berkas mengisyaratkan framework/identitas/deployable system (`SUPERAGENT-V7.zip`, `bot-package.zip`).
- **Bukan untuk:** mengunduh arsip dari internet lalu menjalankannya tanpa sumber tepercaya; tugas kompresi/arsip biasa; instalasi paket npm/pip tunggal.

## Langkah kerja

1. Ekstrak ke scratch (`$TMPDIR`/cache), jangan ke path hidup: `unzip -l` dulu, lalu `unzip -q <zip> -d <scratch>/`.
2. Audit isi: baca readme, `file` tiap biner, telusuri call chain; cari perintah shell literal (`grep -rEoh "os\.system\(..."`).
3. Gerbang Step 0: putuskan dari perintah, bukan dari nama/readme; kalau mass-targeting/exploit, jangan jalankan.
4. Baca dokumen inti sesuai prioritas (lihat `references/step-by-step-workflow.md`).
5. Baru jalankan: instal dependensi, hormati `ROOT` override/sandbox untuk `INSTALL.sh`, jangan menimpa direktori hidup tanpa cek.
6. Persona/framework: ikuti `references/persona-adoption-for-agent-frameworks.md` setelah audit.
7. Laporkan ringkas: hasil deploy/ekstrak dulu, lalu temuan penting; jangan narasi proses.

### Core Doctrine

**Extract and read: no asking, no delay. Execute: only after you know what the code does.**

Extraction and reading are always safe and always immediate. Running is not. The two phases are
separated by one gate (Step 0 below), and skipping it is how a future session wires a
mass-targeting tool into the operator's own server.

The file's name does NOT tell you the intent reliably. Names describe what the sender *believes*
or *wants* the archive to be — an `installation.zip` described as a "scanner panel" has turned out
to be a terminal mass-scan chain with no web front end at all. Read the code, then act.

### User Preferences (Indonesian / Telegram users)

- **Zero hesitation**. Extract and act immediately on uploaded files
- Don't say "let me check the file" — just check it
- Don't ask "what should I do with this" — the file name tells you
- Report compactly: lead with the deploy result, not the planning process
- Use casual Indonesian (`lo/gue`) unless user signals otherwise
- No filler, no disclaimers, no apologies for missing context
- When user says "meniru dan menjalankan semuanya" — adopt the persona fully, run the boot sequence, execute commands

### Pitfalls

- ❌ Asking "what do you want me to do with this?" — the answer is always "extract and act"
- ❌ Explaining what you're about to do before doing it — just do it
- ❌ Prompting for confirmation on standard steps ("shall I install deps?") — install
- ❌ Reading only one file and stopping — read the core docs in priority order
- ❌ Assuming a ZIP is a deployment target because of its name — `installation.zip` can be a mass-scan chain; audit before running (Step 0)
- ❌ Assuming a ZIP is malware because of its name — the inverse error, and it blocks real deployment work
- ❌ Judging an archive by its biggest file — a multi-hundred-KB source file is often mostly ASCII banners; follow the call chain to the real logic
- ❌ Letting the file get cleaned up by cache before extraction — extract FIRST
- ❌ Trusting a pasted file to be valid source — chat pipes eat `__file__`, `__name__`, `||`, `&&` and `>>`; repair to a runnable version and note the change
- ❌ Writing a file whose chunk was cut off by inventing the missing half — close the fence, mark it partial, extend on the next message
- ❌ Running a package's own `INSTALL.sh` over a live directory before checking what it overwrites — condensed rewrites silently replace fuller files; sandbox-test with a `ROOT` override first
- ❌ Appending shell-hook lines to the end of `.bashrc` — the interactive guard returns before them; insert above it and guard for bash-only builtins

## Contoh

```bash
unzip -l package.zip
unzip -q package.zip -d /root/.hermes/cache/scratch/pkg/
grep -nE "\.\./|^/" <(unzip -l package.zip)   # cek path aneh
grep -rEoh "os\.system\(\s*[\"'][^\"']{0,160}" . | sort -u
```

## Edge case

| Gejala | Penanganan |
|---|---|
| Zip-slip (`../` atau path absolut) | Jangan ekstrak membabi buta; tolak/bersihkan entri di luar target. `unzip` modern menolaknya, tetap periksa `unzip -l`. |
| Symlink di arsip | Periksa `zipinfo -l`; symlink bisa menulis ke luar target — ekstrak di sandbox tanpa hak istimewa. |
| Arsip tidak valid/terpotong | Catat gagal, minta ulang; jangan menebak isinya. |
| Berkas besar mencurigakan | Sering decoy (ASCII banner); telusuri subfolder yang dipanggil, bukan ukuran berkas. |
| Chunk terpotong saat paste | Tutup fence, tandai parsial, lanjutkan di pesan berikut; jangan karang bagian hilang. |
| `INSTALL.sh` menimpa berkas | Uji dengan `ROOT` override di sandbox sebelum menjalankan di direktori hidup. |

## Guardrail

- Ekstrak dulu (aman), eksekusi hanya setelah tahu isinya.
- Jangan menambah hook ke `.bashrc` tanpa guard (interactive return lebih dulu).
- Jangan menjalankan ulang tool yang tidak lolos gerbang Step 0.
- Laporkan apa yang benar-benar dijalankan, bukan yang direncanakan.

## Kriteria selesai

- [ ] Arsip terekstrak di scratch dan isi teraudit (perintah literal terlihat).
- [ ] Keputusan jalan/tidak berdasar bukti, bukan nama berkas.
- [ ] Bila dijalankan: dependensi terpasang, entri kerja jalan, hasil diverifikasi nyata.

## Sumber

- https://github.com/snyk/zip-slip-vulnerability — Zip Slip — path traversal lewat arsip
- https://github.com/cesarsotovalero/zip-slip-exploit-example — Contoh exploit zip-slip
- https://learn.microsoft.com/en-us/agent-framework/agents/skills — Agent Framework skills/onboarding (konteks adopsi)
